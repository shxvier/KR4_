"""
SQLAlchemy-модели базы данных.

Задание 9.1 — модель Product с полями id, title, price, count.
После второй миграции добавляется поле description (NOT NULL).
"""

from sqlalchemy import Column, Integer, String, Float

from app.database import Base


class Product(Base):
    """
    Модель товара (Product).

    Поля:
        id          — первичный ключ, автоинкремент
        title       — название товара (строка, обязательное)
        price       — цена товара (вещественное число, обязательное)
        count       — количество товара на складе (целое число, обязательное)
        description — описание товара (строка, NOT NULL, добавлено во 2-й миграции)
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False, comment="Название товара")
    price = Column(Float, nullable=False, comment="Цена товара")
    count = Column(Integer, nullable=False, default=0, comment="Количество на складе")

    # --- Поле добавляется во второй миграции (Задание 9.1, шаг 5) ---
    description = Column(
        String(1000),
        nullable=False,
        default="",
        server_default="",
        comment="Описание товара"
    )

    def __repr__(self) -> str:
        return (
            f"<Product(id={self.id}, title='{self.title}', "
            f"price={self.price}, count={self.count})>"
        )
