"""
Настройка подключения к базе данных через SQLAlchemy.
Используется SQLite в качестве СУБД.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import DATABASE_URL

# --- Создаём движок SQLAlchemy ---
# check_same_thread=False нужен для SQLite, чтобы разрешить
# использование соединения из разных потоков (требуется FastAPI)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # только для SQLite
    echo=True,  # логирование SQL-запросов в консоль (для отладки)
)

# --- Фабрика сессий ---
# autocommit=False — транзакции коммитятся вручную
# autoflush=False — данные не отправляются в БД автоматически до явного flush
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# --- Базовый класс для моделей ---
Base = declarative_base()


def get_db():
    """
    Dependency-функция для получения сессии БД.
    Используется в FastAPI через Depends(get_db).
    Гарантирует закрытие сессии после завершения запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
