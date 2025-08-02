"""
Модуль для парсинга лог-файлов.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime


class LogParser:
    """Класс для парсинга лог-файлов в формате JSON."""

    def parse_file(
        self, file_path: Path, filter_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Парсинг лог-файла.

        Args:
            file_path: Путь к файлу
            filter_date: Дата для фильтрации записей

        Returns:
            Список словарей с данными логов
        """
        logs = []

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        log_entry = json.loads(line)

                        # Валидация обязательных полей
                        if not self._validate_log_entry(log_entry):
                            print(
                                "Предупреждение: пропущена запись в строке "
                                f"{line_num} файла {file_path}"
                            )
                            continue

                        # Фильтрация по дате, если указана
                        if filter_date and not self._matches_date_filter(
                            log_entry, filter_date
                        ):
                            continue

                        logs.append(log_entry)

                    except json.JSONDecodeError as e:
                        print(
                            "Предупреждение: ошибка парсинга JSON в строке "
                            f"{line_num} файла {file_path}: {e}"
                        )
                        continue

        except IOError as e:
            raise Exception(f"Ошибка чтения файла {file_path}: {e}")

        return logs

    def _validate_log_entry(self, log_entry: Dict[str, Any]) -> bool:
        """
        Валидация записи лога.

        Args:
            log_entry: Запись лога

        Returns:
            True, если запись валидна
        """
        required_fields = ["endpoint", "response_time"]

        for field in required_fields:
            if field not in log_entry:
                return False

        # Проверка типов данных
        try:
            float(log_entry["response_time"])
        except (ValueError, TypeError):
            return False

        return True

    def _matches_date_filter(
        self, log_entry: Dict[str, Any], filter_date: datetime
    ) -> bool:
        """
        Проверка соответствия записи фильтру по дате.

        Args:
            log_entry: Запись лога
            filter_date: Дата для фильтрации

        Returns:
            True, если запись соответствует фильтру
        """
        if "timestamp" not in log_entry:
            return True  # Если нет временной метки, не фильтруем

        try:
            # Парсинг различных форматов даты
            timestamp_str = log_entry["timestamp"]

            # Попробуем разные форматы
            date_formats = [
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%d",
            ]

            log_date = None
            for fmt in date_formats:
                try:
                    log_date = datetime.strptime(timestamp_str, fmt)
                    break
                except ValueError:
                    continue

            if log_date is None:
                return True  # Если не удалось распарсить дату, не фильтруем

            return log_date.date() == filter_date.date()

        except (ValueError, TypeError, KeyError):
            return True  # В случае ошибки не фильтруем
