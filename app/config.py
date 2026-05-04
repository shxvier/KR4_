"""
Конфигурация приложения.
Загружает настройки из .env файла с помощью python-dotenv.
"""

import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# URL подключения к базе данных (по умолчанию — SQLite)
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# Название и версия приложения
APP_TITLE: str = os.getenv("APP_TITLE", "FastAPI Control Work")
APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")

# Режим отладки
DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
