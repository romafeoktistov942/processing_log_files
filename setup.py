"""
Конфигурация установки проекта обработки лог-файлов.
"""

from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [
        line.strip()
        for line in fh
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="log-processor",
    version="1.0.0",
    author="Roman",
    description="Скрипт для обработки лог-файлов и формирования отчетов",
    long_description=long_description,
    long_description_content_type="text/markdown",
    py_modules=["main", "log_parser", "reports"],
    python_requires=">=3.8",
    install_requires=requirements,
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    entry_points={
        "console_scripts": [
            "log-processor=main:main",
        ],
    },
)
