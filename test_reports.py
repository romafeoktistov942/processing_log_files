"""
Тесты для модуля reports.
"""

import pytest
from reports import AverageReport, UserAgentReport, ReportFactory


class TestAverageReport:
    """Тесты для класса AverageReport."""

    def setup_method(self):
        """Настройка для каждого теста."""
        self.report = AverageReport()

    def test_generate_report_single_endpoint(self):
        """Тест генерации отчета для одного эндпоинта."""
        logs = [
            {"endpoint": "/api/users", "response_time": 100},
            {"endpoint": "/api/users", "response_time": 200},
            {"endpoint": "/api/users", "response_time": 300},
        ]

        result = self.report.generate(logs)

        assert len(result) == 1
        assert result[0]["Эндпоинт"] == "/api/users"
        assert result[0]["Количество запросов"] == 3
        assert result[0]["Среднее время ответа (мс)"] == 200.0

    def test_generate_report_multiple_endpoints(self):
        """Тест генерации отчета для нескольких эндпоинтов."""
        logs = [
            {"endpoint": "/api/users", "response_time": 100},
            {"endpoint": "/api/users", "response_time": 200},
            {"endpoint": "/api/orders", "response_time": 150},
            {"endpoint": "/api/orders", "response_time": 250},
            {"endpoint": "/api/orders", "response_time": 350},
        ]

        result = self.report.generate(logs)

        assert len(result) == 2

        # Проверяем сортировку по количеству запросов (по убыванию)
        assert result[0]["Эндпоинт"] == "/api/orders"
        assert result[0]["Количество запросов"] == 3
        assert result[0]["Среднее время ответа (мс)"] == 250.0

        assert result[1]["Эндпоинт"] == "/api/users"
        assert result[1]["Количество запросов"] == 2
        assert result[1]["Среднее время ответа (мс)"] == 150.0

    def test_generate_report_empty_logs(self):
        """Тест генерации отчета для пустого списка логов."""
        logs = []
        result = self.report.generate(logs)
        assert result == []

    def test_generate_report_with_float_response_times(self):
        """Тест генерации отчета с дробными значениями времени ответа."""
        logs = [
            {"endpoint": "/api/users", "response_time": 123.45},
            {"endpoint": "/api/users", "response_time": 234.56},
        ]

        result = self.report.generate(logs)

        assert len(result) == 1
        # (123.45 + 234.56) / 2 = 179.005, округляется до 179.0
        assert result[0]["Среднее время ответа (мс)"] == 179.0


class TestUserAgentReport:
    """Тесты для класса UserAgentReport."""

    def setup_method(self):
        """Настройка для каждого теста."""
        self.report = UserAgentReport()

    def test_generate_report_with_user_agents(self):
        """Тест генерации отчета по User-Agent."""
        logs = [
            {
                "endpoint": "/api/users",
                "response_time": 100,
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/91.0.4472.124 Safari/537.36",
            },
            {
                "endpoint": "/api/orders",
                "response_time": 200,
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
                "AppleWebKit/605.1.15 (KHTML, like Gecko) "
                "Version/14.1.1 Safari/605.1.15",
            },
            {
                "endpoint": "/api/products",
                "response_time": 150,
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/91.0.4472.124 Safari/537.36",
            },
        ]

        result = self.report.generate(logs)

        assert len(result) == 2

        # Проверяем сортировку по количеству запросов (по убыванию)
        assert result[0]["Браузер"] == "Chrome"
        assert result[0]["Количество запросов"] == 2

        assert result[1]["Браузер"] == "Safari"
        assert result[1]["Количество запросов"] == 1

    def test_generate_report_without_user_agent(self):
        """Тест генерации отчета без поля user_agent."""
        logs = [
            {"endpoint": "/api/users", "response_time": 100},
            {"endpoint": "/api/orders", "response_time": 200},
        ]

        result = self.report.generate(logs)
        assert result == []

    def test_extract_browser_chrome(self):
        """Тест извлечения Chrome из User-Agent."""
        user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        browser = self.report._extract_browser(user_agent)
        assert browser == "Chrome"

    def test_extract_browser_firefox(self):
        """Тест извлечения Firefox из User-Agent."""
        user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) "
            "Gecko/20100101 Firefox/89.0"
        )
        browser = self.report._extract_browser(user_agent)
        assert browser == "Firefox"

    def test_extract_browser_safari(self):
        """Тест извлечения Safari из User-Agent."""
        user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/605.1.15 "
            "(KHTML, like Gecko) Version/14.1.1 Safari/605.1.15"
        )
        browser = self.report._extract_browser(user_agent)
        assert browser == "Safari"

    def test_extract_browser_edge(self):
        """Тест извлечения Edge из User-Agent."""
        user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/91.0.4472.124 "
            "Safari/537.36 Edg/91.0.864.59"
        )
        browser = self.report._extract_browser(user_agent)
        assert browser == "Edge"

    def test_extract_browser_unknown(self):
        """Тест извлечения неизвестного браузера из User-Agent."""
        user_agent = "Some Unknown Browser/1.0"
        browser = self.report._extract_browser(user_agent)
        assert browser == "Other"


class TestReportFactory:
    """Тесты для класса ReportFactory."""

    def test_create_average_report(self):
        """Тест создания отчета average."""
        report = ReportFactory.create_report("average")
        assert isinstance(report, AverageReport)

    def test_create_user_agent_report(self):
        """Тест создания отчета user_agent."""
        report = ReportFactory.create_report("user_agent")
        assert isinstance(report, UserAgentReport)

    def test_create_unsupported_report(self):
        """Тест создания неподдерживаемого отчета."""
        with pytest.raises(ValueError) as exc_info:
            ReportFactory.create_report("unsupported")

        assert "Неподдерживаемый тип отчета" in str(exc_info.value)

    def test_get_available_reports(self):
        """Тест получения списка доступных отчетов."""
        reports = ReportFactory.get_available_reports()
        assert "average" in reports
        assert "user_agent" in reports

    def test_register_new_report(self):
        """Тест регистрации нового типа отчета."""

        class TestReport(AverageReport):
            pass

        ReportFactory.register_report("test", TestReport)

        report = ReportFactory.create_report("test")
        assert isinstance(report, TestReport)

        # Проверяем, что новый отчет появился в списке доступных
        reports = ReportFactory.get_available_reports()
        assert "test" in reports
