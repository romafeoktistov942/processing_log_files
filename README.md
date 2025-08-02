# Обработка лог-файлов

Скрипт для обработки лог-файлов в формате JSON и формирования отчетов.

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Использование

### Основной синтаксис
```bash
python main.py --file <путь_к_файлу> --report <тип_отчета> [--date <дата>]
```

### Примеры запуска

**Генерация отчета по среднему времени ответа:**
```bash
python main.py --file logs/access.log --report average
```

**Обработка нескольких файлов:**
```bash
python main.py --file logs/access1.log logs/access2.log --report average
```

**Фильтрация по дате:**
```bash
python main.py --file logs/access.log --report average --date 2025-01-01
```

**Отчет по браузерам пользователей:**
```bash
python main.py --file logs/access.log --report user_agent
```

## Поддерживаемые типы отчетов

- `average` - отчет со средним временем ответа по эндпоинтам
- `user_agent` - отчет по браузерам пользователей

## Формат лог-файлов

Лог-файлы должны быть в формате JSON, одна запись на строку:

```json
{"endpoint": "/api/users", "response_time": 123.45, "timestamp": "2025-01-01 10:00:00"}
{"endpoint": "/api/orders", "response_time": 67.89, "timestamp": "2025-01-01 10:01:00"}
```

Обязательные поля:
- `endpoint` - URL эндпоинта
- `response_time` - время ответа в миллисекундах

Опциональные поля:
- `timestamp` - временная метка (для фильтрации по дате)
- `user_agent` - User-Agent браузера (для отчета user_agent)

## Запуск тестов

```bash
# Запуск всех тестов
pytest

# Запуск с покрытием кода
pytest --cov=. --cov-report=html

# Запуск конкретного файла тестов
pytest test_log_parser.py

# Запуск с подробным выводом
pytest -v
```

## Покрытие кода

Проект имеет покрытие кода тестами на уровне 97%:
- `log_parser.py`: 93%
- `main.py`: 88% 
- `reports.py`: 97%

## Запуск примеров

Используйте скрипт `examples.sh` для демонстрации всех возможностей:

```bash
./examples.sh
```

## Архитектура

Проект спроектирован с возможностью легкого добавления новых типов отчетов:

1. Создайте новый класс, наследующийся от `BaseReport`
2. Реализуйте метод `generate()`
3. Зарегистрируйте отчет через `ReportFactory.register_report()`

Пример добавления нового отчета:

```python
from reports import BaseReport, ReportFactory

class StatusCodeReport(BaseReport):
    def generate(self, logs):
        # Ваша логика генерации отчета
        pass

# Регистрация нового отчета
ReportFactory.register_report('status_codes', StatusCodeReport)
```
