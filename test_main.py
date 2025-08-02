"""
Интеграционные тесты для основного скрипта.
"""

import json
import tempfile
import subprocess
import sys
from pathlib import Path


class TestMainIntegration:
    """Интеграционные тесты для main.py."""

    def create_test_log_file(self, logs_data, suffix=".log"):
        """Создание временного лог-файла для тестирования."""
        temp_file = tempfile.NamedTemporaryFile(
            mode="w", suffix=suffix, delete=False
        )
        for log_entry in logs_data:
            temp_file.write(json.dumps(log_entry) + "\n")
        temp_file.close()
        return Path(temp_file.name)

    def run_main_script(self, args):
        """Запуск основного скрипта с заданными аргументами."""
        cmd = [sys.executable, "main.py"] + args
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=Path(__file__).parent
        )
        return result

    def test_average_report_single_file(self):
        """Тест генерации отчета average для одного файла."""
        test_logs = [
            {"endpoint": "/api/users", "response_time": 100},
            {"endpoint": "/api/users", "response_time": 200},
            {"endpoint": "/api/orders", "response_time": 150},
        ]

        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(
                ["--file", str(log_file), "--report", "average"]
            )

            assert result.returncode == 0
            assert "Отчет: average" in result.stdout
            assert "Обработано записей: 3" in result.stdout
            assert "/api/users" in result.stdout
            assert "/api/orders" in result.stdout

        finally:
            log_file.unlink()

    def test_average_report_multiple_files(self):
        """Тест генерации отчета average для нескольких файлов."""
        test_logs1 = [
            {"endpoint": "/api/users", "response_time": 100},
            {"endpoint": "/api/orders", "response_time": 150},
        ]

        test_logs2 = [
            {"endpoint": "/api/users", "response_time": 200},
            {"endpoint": "/api/products", "response_time": 120},
        ]

        log_file1 = self.create_test_log_file(test_logs1)
        log_file2 = self.create_test_log_file(test_logs2)

        try:
            result = self.run_main_script(
                [
                    "--file",
                    str(log_file1),
                    str(log_file2),
                    "--report",
                    "average",
                ]
            )

            assert result.returncode == 0
            assert "Обработано записей: 4" in result.stdout
            assert "/api/users" in result.stdout
            assert "/api/orders" in result.stdout
            assert "/api/products" in result.stdout

        finally:
            log_file1.unlink()
            log_file2.unlink()

    def test_date_filter(self):
        """Тест фильтрации по дате."""
        test_logs = [
            {
                "endpoint": "/api/users",
                "response_time": 100,
                "timestamp": "2025-01-01 10:00:00",
            },
            {
                "endpoint": "/api/orders",
                "response_time": 150,
                "timestamp": "2025-01-02 10:00:00",
            },
        ]

        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(
                [
                    "--file",
                    str(log_file),
                    "--report",
                    "average",
                    "--date",
                    "2025-01-01",
                ]
            )

            assert result.returncode == 0
            assert "Фильтр по дате: 2025-01-01" in result.stdout
            assert "Обработано записей: 1" in result.stdout

        finally:
            log_file.unlink()

    def test_nonexistent_file(self):
        """Тест обработки несуществующего файла."""
        result = self.run_main_script(
            ["--file", "/nonexistent/file.log", "--report", "average"]
        )

        assert result.returncode == 1
        assert "файл /nonexistent/file.log не найден" in result.stderr

    def test_unsupported_report_type(self):
        """Тест обработки неподдерживаемого типа отчета."""
        test_logs = [{"endpoint": "/api/users", "response_time": 100}]
        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(
                ["--file", str(log_file), "--report", "unsupported"]
            )

            assert result.returncode == 1
            assert "Неподдерживаемый тип отчета" in result.stderr

        finally:
            log_file.unlink()

    def test_invalid_date_format(self):
        """Тест обработки неверного формата даты."""
        test_logs = [{"endpoint": "/api/users", "response_time": 100}]
        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(
                [
                    "--file",
                    str(log_file),
                    "--report",
                    "average",
                    "--date",
                    "invalid-date",
                ]
            )

            assert result.returncode == 1
            assert "неверный формат даты" in result.stderr

        finally:
            log_file.unlink()

    def test_empty_logs_after_filtering(self):
        """Тест обработки пустого результата после фильтрации."""
        test_logs = [
            {
                "endpoint": "/api/users",
                "response_time": 100,
                "timestamp": "2025-01-01 10:00:00",
            },
        ]

        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(
                [
                    "--file",
                    str(log_file),
                    "--report",
                    "average",
                    "--date",
                    "2025-01-02",
                ]
            )

            assert result.returncode == 0
            assert "Нет данных для обработки" in result.stdout

        finally:
            log_file.unlink()

    def test_missing_required_arguments(self):
        """Тест обработки отсутствующих обязательных аргументов."""
        # Тест без --file
        result = self.run_main_script(["--report", "average"])
        assert result.returncode == 2

        # Тест без --report
        test_logs = [{"endpoint": "/api/users", "response_time": 100}]
        log_file = self.create_test_log_file(test_logs)

        try:
            result = self.run_main_script(["--file", str(log_file)])
            assert result.returncode == 2
        finally:
            log_file.unlink()
