"""
Скрипт для добавления начальных записей в таблицу Product.
Запуск: python seed.py

Добавляет две записи согласно Заданию 9.1, шаг 4.
"""

from app.database import SessionLocal
from app.models import Product


def seed():
    """Добавляет две начальные записи в таблицу Product."""
    session = SessionLocal()
    try:
        # Проверяем, есть ли уже записи (чтобы не дублировать при повторном запуске)
        existing = session.query(Product).count()
        if existing > 0:
            print(f"В таблице уже есть {existing} записей. Сид пропущен.")
            return

        # Создаём две начальные записи
        products = [
            Product(
                title="Ноутбук ASUS VivoBook",
                price=54990.0,
                count=15,
                description="Ноутбук для работы и учёбы, 15.6 дюймов, 8 ГБ ОЗУ",
            ),
            Product(
                title="Мышь Logitech G502",
                price=4990.0,
                count=42,
                description="Игровая мышь с высокоточным сенсором HERO 25K",
            ),
        ]

        session.add_all(products)
        session.commit()
        print(f"✅ Успешно добавлено {len(products)} записей в таблицу Product.")

        # Выводим добавленные записи
        for p in products:
            print(f"   → {p}")

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при добавлении данных: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    seed()
