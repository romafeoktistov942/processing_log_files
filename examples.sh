#!/bin/bash

# Примеры запуска скрипта для обработки лог-файлов

echo "=== Пример 1: Базовый отчет по среднему времени ответа ==="
python3 main.py --file sample_logs/access.log --report average

echo -e "\n=== Пример 2: Обработка нескольких файлов ==="
python3 main.py --file sample_logs/access.log sample_logs/auth.log --report average

echo -e "\n=== Пример 3: Фильтрация по дате ==="
python3 main.py --file sample_logs/access.log --report average --date 2025-01-01

echo -e "\n=== Пример 4: Отчет по браузерам пользователей ==="
python3 main.py --file sample_logs/access.log --report user_agent

echo -e "\n=== Пример 5: Комбинация нескольких файлов с фильтрацией по дате ==="
python3 main.py --file sample_logs/access.log sample_logs/auth.log --report average --date 2025-01-02
