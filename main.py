#!/usr/bin/env python3
"""
Скрипт для обработки лог-файлов и формирования отчетов.
"""

import argparse
import sys
from pathlib import Path
from typing import List
from datetime import datetime

from tabulate import tabulate

from reports import ReportFactory
from log_parser import LogParser


def parse_arguments() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Обработка лог-файлов и формирование отчетов"
    )

    parser.add_argument(
        "--file",
        type=str,
        nargs="+",
        required=True,
        help="Путь к лог-файлу(ам)",
    )

    parser.add_argument(
        "--report",
        type=str,
        required=True,
        help="Тип отчета (например: average)",
    )

    parser.add_argument(
        "--date",
        type=str,
        help="Дата для фильтрации записей (формат: YYYY-MM-DD)",
    )

    return parser.parse_args()


def validate_files(file_paths: List[str]) -> List[Path]:
    """Проверка существования файлов."""
    validated_files = []

    for file_path in file_paths:
        path = Path(file_path)
        if not path.exists():
            print(f"Ошибка: файл {file_path} не найден", file=sys.stderr)
            sys.exit(1)
        if not path.is_file():
            print(f"Ошибка: {file_path} не является файлом", file=sys.stderr)
            sys.exit(1)
        validated_files.append(path)

    return validated_files


def validate_date(date_str: str) -> datetime:
    """Валидация формата даты."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print(
            f"Ошибка: неверный формат даты {date_str}. Используйте YYYY-MM-DD",
            file=sys.stderr,
        )
        sys.exit(1)


def main():
    """Основная функция."""
    args = parse_arguments()

    # Валидация файлов
    files = validate_files(args.file)

    # Валидация даты, если указана
    filter_date = None
    if args.date:
        filter_date = validate_date(args.date)

    # Инициализация парсера логов
    log_parser = LogParser()

    # Парсинг всех лог-файлов
    all_logs = []
    for file_path in files:
        try:
            logs = log_parser.parse_file(file_path, filter_date)
            all_logs.extend(logs)
        except Exception as e:
            print(
                f"Ошибка при обработке файла {file_path}: {e}", file=sys.stderr
            )
            sys.exit(1)

    if not all_logs:
        print("Нет данных для обработки")
        return

    # Создание отчета
    try:
        report_generator = ReportFactory.create_report(args.report)
        report_data = report_generator.generate(all_logs)

        # Вывод отчета в консоль
        print(f"\nОтчет: {args.report}")
        print(f"Обработано записей: {len(all_logs)}")
        if filter_date:
            print(f"Фильтр по дате: {args.date}")
        print()

        print(tabulate(report_data, headers="keys", tablefmt="grid"))

    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка при создании отчета: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
