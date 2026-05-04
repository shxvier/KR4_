"""
Pydantic-схемы (модели данных) для валидации запросов и ответов.

Блок 2 — схемы ответов с ошибками.
Блок 3 — модель User с кастомной валидацией.
"""

from typing import Optional
from pydantic import BaseModel, EmailStr, Field, conint, constr


# ============================================================
# Блок 2: Схемы для кастомной обработки ошибок (Задание 10.1)
# ============================================================

class ErrorResponse(BaseModel):
    """
    Единая структура ответа при ошибке.
    Используется обработчиками CustomExceptionA и CustomExceptionB.
    """
    success: bool = False
    status_code: int = Field(..., description="HTTP-статус код ошибки")
    error_type: str = Field(..., description="Тип (класс) исключения")
    message: str = Field(..., description="Человекочитаемое описание ошибки")


class ValidationErrorDetail(BaseModel):
    """Детали одной ошибки валидации."""
    field: str = Field(..., description="Название поля с ошибкой")
    message: str = Field(..., description="Описание ошибки")
    type: str = Field(..., description="Тип ошибки валидации")


class ValidationErrorResponse(BaseModel):
    """
    Структура ответа при ошибках валидации (RequestValidationError).
    Возвращает список конкретных ошибок по каждому полю.
    """
    success: bool = False
    status_code: int = 422
    error_type: str = "ValidationError"
    message: str = "Ошибка валидации входных данных"
    details: list[ValidationErrorDetail] = Field(
        ..., description="Подробности по каждому полю"
    )


# ============================================================
# Блок 3: Модель User с валидацией данных (Задание 10.2)
# ============================================================

class UserCreate(BaseModel):
    """
    Модель для создания пользователя с валидацией.

    Правила валидации:
        - username:  строка (обязательное)
        - age:       целое число, строго больше 18
        - email:     валидный email-адрес (проверяется через EmailStr)
        - password:  строка от 8 до 16 символов
        - phone:     необязательное поле, по умолчанию 'Unknown'
    """
    username: str = Field(
        ...,
        min_length=1,
        description="Имя пользователя",
        examples=["ivan_petrov"],
    )
    age: conint(gt=18) = Field(  # type: ignore[valid-type]
        ...,
        description="Возраст (строго больше 18)",
        examples=[25],
    )
    email: EmailStr = Field(
        ...,
        description="Email-адрес пользователя",
        examples=["user@example.com"],
    )
    password: constr(min_length=8, max_length=16) = Field(  # type: ignore[valid-type]
        ...,
        description="Пароль (от 8 до 16 символов)",
        examples=["SecureP@ss1"],
    )
    phone: Optional[str] = Field(
        default="Unknown",
        description="Номер телефона (необязательно)",
        examples=["+7-999-123-45-67"],
    )


class UserResponse(BaseModel):
    """
    Модель ответа после успешного создания/получения пользователя.
    Пароль НЕ возвращается в ответе.
    """
    id: int
    username: str
    age: int
    email: str
    phone: Optional[str] = "Unknown"


# ============================================================
# Схемы для Product (Блок 1)
# ============================================================

class ProductBase(BaseModel):
    """Базовая схема продукта."""
    title: str
    price: float
    count: int
    description: str = ""


class ProductCreate(ProductBase):
    """Схема для создания продукта."""
    pass


class ProductResponse(ProductBase):
    """Схема ответа с ID продукта."""
    id: int

    model_config = {"from_attributes": True}
