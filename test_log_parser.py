"""
Тесты для модуля log_parser.
"""

import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime

from log_parser import LogParser


class TestLogParser:
    """Тесты для класса LogParser."""

    def setup_method(self):
        """Настройка для каждого теста."""
        self.parser = LogParser()

    def test_parse_valid_log_file(self):
        """Тест парсинга валидного лог-файла."""
        test_data = [
            {"endpoint": "/api/users", "response_time": 123.45},
            {"endpoint": "/api/orders", "response_time": 67.89},
        ]

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".log", delete=False
        ) as f:
            for entry in test_data:
                f.write(json.dumps(entry) + "\n")
            temp_path = Path(f.name)

        try:
            result = self.parser.parse_file(temp_path)

            assert len(result) == 2
            assert result[0]["endpoint"] == "/api/users"
            assert result[0]["response_time"] == 123.45
            assert result[1]["endpoint"] == "/api/orders"
            assert result[1]["response_time"] == 67.89
        finally:
            temp_path.unlink()

    def test_parse_file_with_invalid_json(self):
        """Тест парсинга файла с невалидным JSON."""
        test_data = [
            '{"endpoint": "/api/users", "response_time": 123.45}',
            "invalid json line",
            '{"endpoint": "/api/orders", "response_time": 67.89}',
        ]

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".log", delete=False
        ) as f:
            for entry in test_data:
                f.write(entry + "\n")
            temp_path = Path(f.name)

        try:
            result = self.parser.parse_file(temp_path)

            # Должны получить только валидные записи
            assert len(result) == 2
            assert result[0]["endpoint"] == "/api/users"
            assert result[1]["endpoint"] == "/api/orders"
        finally:
            temp_path.unlink()

    def test_parse_file_with_missing_fields(self):
        """Тест парсинга файла с отсутствующими обязательными полями."""
        test_data = [
            {"endpoint": "/api/users", "response_time": 123.45},
            {"endpoint": "/api/orders"},  # Отсутствует response_time
            {"response_time": 67.89},  # Отсутствует endpoint
        ]

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".log", delete=False
        ) as f:
            for entry in test_data:
                f.write(json.dumps(entry) + "\n")
            temp_path = Path(f.name)

        try:
            result = self.parser.parse_file(temp_path)

            # Должна остаться только одна валидная запись
            assert len(result) == 1
            assert result[0]["endpoint"] == "/api/users"
        finally:
            temp_path.unlink()

    def test_parse_file_with_date_filter(self):
        """Тест парсинга файла с фильтрацией по дате."""
        test_data = [
            {
                "endpoint": "/api/users",
                "response_time": 123.45,
                "timestamp": "2025-01-01 10:00:00",
            },
            {
                "endpoint": "/api/orders",
                "response_time": 67.89,
                "timestamp": "2025-01-02 10:00:00",
            },
            {
                "endpoint": "/api/products",
                "response_time": 45.67,
                "timestamp": "2025-01-01 11:00:00",
            },
        ]

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".log", delete=False
        ) as f:
            for entry in test_data:
                f.write(json.dumps(entry) + "\n")
            temp_path = Path(f.name)

        try:
            filter_date = datetime(2025, 1, 1)
            result = self.parser.parse_file(temp_path, filter_date)

            # Должны получить только записи за 2025-01-01
            assert len(result) == 2
            assert all("2025-01-01" in entry["timestamp"] for entry in result)
        finally:
            temp_path.unlink()

    def test_parse_empty_file(self):
        """Тест парсинга пустого файла."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".log", delete=False
        ) as f:
            temp_path = Path(f.name)

        try:
            result = self.parser.parse_file(temp_path)
            assert result == []
        finally:
            temp_path.unlink()

    def test_parse_nonexistent_file(self):
        """Тест парсинга несуществующего файла."""
        nonexistent_path = Path("/nonexistent/file.log")

        with pytest.raises(Exception) as exc_info:
            self.parser.parse_file(nonexistent_path)

        assert "Ошибка чтения файла" in str(exc_info.value)

    def test_validate_log_entry_valid(self):
        """Тест валидации правильной записи лога."""
        valid_entry = {"endpoint": "/api/users", "response_time": 123.45}
        assert self.parser._validate_log_entry(valid_entry) is True

    def test_validate_log_entry_missing_endpoint(self):
        """Тест валидации записи без endpoint."""
        invalid_entry = {"response_time": 123.45}
        assert self.parser._validate_log_entry(invalid_entry) is False

    def test_validate_log_entry_missing_response_time(self):
        """Тест валидации записи без response_time."""
        invalid_entry = {"endpoint": "/api/users"}
        assert self.parser._validate_log_entry(invalid_entry) is False

    def test_validate_log_entry_invalid_response_time(self):
        """Тест валидации записи с невалидным response_time."""
        invalid_entry = {"endpoint": "/api/users", "response_time": "invalid"}
        assert self.parser._validate_log_entry(invalid_entry) is False

    def test_matches_date_filter_with_timestamp(self):
        """Тест фильтрации по дате с временной меткой."""
        log_entry = {
            "endpoint": "/api/users",
            "response_time": 123.45,
            "timestamp": "2025-01-01 10:00:00",
        }
        filter_date = datetime(2025, 1, 1)

        assert self.parser._matches_date_filter(log_entry, filter_date) is True

    def test_matches_date_filter_no_timestamp(self):
        """Тест фильтрации по дате без временной метки."""
        log_entry = {"endpoint": "/api/users", "response_time": 123.45}
        filter_date = datetime(2025, 1, 1)

        # Без временной метки запись должна проходить фильтр
        assert self.parser._matches_date_filter(log_entry, filter_date) is True

    def test_matches_date_filter_different_formats(self):
        """Тест фильтрации по дате с разными форматами времени."""
        formats_and_dates = [
            ("2025-01-01 10:00:00", True),
            ("2025-01-01T10:00:00", True),
            ("2025-01-01T10:00:00Z", True),
            ("2025-01-01", True),
            ("2025-01-02 10:00:00", False),
        ]

        filter_date = datetime(2025, 1, 1)

        for timestamp, expected in formats_and_dates:
            log_entry = {
                "endpoint": "/api/users",
                "response_time": 123.45,
                "timestamp": timestamp,
            }
            result = self.parser._matches_date_filter(log_entry, filter_date)
            assert result == expected, f"Failed for timestamp: {timestamp}"
