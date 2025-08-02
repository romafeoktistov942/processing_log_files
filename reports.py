"""
Модуль для создания отчетов.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from collections import defaultdict


class BaseReport(ABC):
    """Базовый класс для отчетов."""

    @abstractmethod
    def generate(self, logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Генерация отчета.

        Args:
            logs: Список логов для обработки

        Returns:
            Данные отчета в виде списка словарей
        """
        pass


class AverageReport(BaseReport):
    """Отчет со средним временем ответа по эндпоинтам."""

    def generate(self, logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Генерация отчета со средним временем ответа.

        Args:
            logs: Список логов для обработки

        Returns:
            Данные отчета с колонками: endpoint, count, avg_response_time
        """
        endpoint_stats = defaultdict(lambda: {"total_time": 0, "count": 0})

        # Агрегация данных по эндпоинтам
        for log in logs:
            endpoint = log["endpoint"]
            response_time = float(log["response_time"])

            endpoint_stats[endpoint]["total_time"] += response_time
            endpoint_stats[endpoint]["count"] += 1

        # Формирование результата
        result = []
        for endpoint, stats in endpoint_stats.items():
            avg_response_time = stats["total_time"] / stats["count"]
            result.append(
                {
                    "Эндпоинт": endpoint,
                    "Количество запросов": stats["count"],
                    "Среднее время ответа (мс)": round(avg_response_time, 2),
                }
            )

        # Сортировка по количеству запросов (по убыванию)
        result.sort(key=lambda x: x["Количество запросов"], reverse=True)

        return result


class UserAgentReport(BaseReport):
    """Отчет по User-Agent браузеров (дополнительный функционал)."""

    def generate(self, logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Генерация отчета по User-Agent.

        Args:
            logs: Список логов для обработки

        Returns:
            Данные отчета с колонками: user_agent, count
        """
        user_agent_stats = defaultdict(int)

        # Агрегация данных по User-Agent
        for log in logs:
            if "user_agent" in log:
                user_agent = log["user_agent"]
                # Извлекаем название браузера из User-Agent
                browser = self._extract_browser(user_agent)
                user_agent_stats[browser] += 1

        # Формирование результата
        result = []
        for browser, count in user_agent_stats.items():
            result.append({"Браузер": browser, "Количество запросов": count})

        # Сортировка по количеству запросов (по убыванию)
        result.sort(key=lambda x: x["Количество запросов"], reverse=True)

        return result

    def _extract_browser(self, user_agent: str) -> str:
        """
        Извлечение названия браузера из User-Agent строки.

        Args:
            user_agent: Строка User-Agent

        Returns:
            Название браузера
        """
        user_agent_lower = user_agent.lower()

        if "chrome" in user_agent_lower and "edg" not in user_agent_lower:
            return "Chrome"
        elif "firefox" in user_agent_lower:
            return "Firefox"
        elif "safari" in user_agent_lower and "chrome" not in user_agent_lower:
            return "Safari"
        elif "edg" in user_agent_lower:
            return "Edge"
        elif "opera" in user_agent_lower:
            return "Opera"
        else:
            return "Other"


class ReportFactory:
    """Фабрика для создания отчетов."""

    _reports = {
        "average": AverageReport,
        "user_agent": UserAgentReport,
    }

    @classmethod
    def create_report(cls, report_type: str) -> BaseReport:
        """
        Создание экземпляра отчета по типу.

        Args:
            report_type: Тип отчета

        Returns:
            Экземпляр отчета

        Raises:
            ValueError: Если тип отчета не поддерживается
        """
        if report_type not in cls._reports:
            available_reports = ", ".join(cls._reports.keys())
            raise ValueError(
                f"Неподдерживаемый тип отчета: {report_type}. "
                f"Доступные типы: {available_reports}"
            )

        return cls._reports[report_type]()

    @classmethod
    def register_report(cls, report_type: str, report_class: type):
        """
        Регистрация нового типа отчета.

        Args:
            report_type: Тип отчета
            report_class: Класс отчета
        """
        cls._reports[report_type] = report_class

    @classmethod
    def get_available_reports(cls) -> List[str]:
        """Получение списка доступных типов отчетов."""
        return list(cls._reports.keys())
