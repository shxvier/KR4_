"""
Главный модуль приложения FastAPI.

Объединяет все блоки контрольной работы:
  - Блок 1: CRUD для Product + подключение к БД
  - Блок 2: Кастомная обработка ошибок (CustomExceptionA, CustomExceptionB)
  - Блок 3: Валидация данных (User)
  - Блок 4: In-memory CRUD для пользователей (для асинхронного тестирования)
"""

import threading
from fastapi import FastAPI, Depends, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request
from sqlalchemy.orm import Session

from app.config import APP_TITLE, APP_VERSION
from app.database import get_db, engine, Base
from app.models import Product
from app.schemas import (
    ErrorResponse,
    ValidationErrorDetail,
    ValidationErrorResponse,
    UserCreate,
    UserResponse,
    ProductCreate,
    ProductResponse,
)
from app.exceptions import (
    CustomExceptionA,
    CustomExceptionB,
    handle_custom_exception_a,
    handle_custom_exception_b,
)

# ============================================================
# Создание приложения FastAPI
# ============================================================

app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="Контрольная работа по FastAPI: БД, миграции, валидация, тесты",
)

# --- Создаём таблицы при старте (для разработки без Alembic) ---
Base.metadata.create_all(bind=engine)


# ============================================================
# Регистрация обработчиков кастомных исключений (Блок 2)
# ============================================================

app.add_exception_handler(CustomExceptionA, handle_custom_exception_a)
app.add_exception_handler(CustomExceptionB, handle_custom_exception_b)


# ============================================================
# Кастомный обработчик ошибок валидации (Блок 3, Задание 10.2)
# ============================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Перехватывает ошибки валидации Pydantic и возвращает
    понятный, структурированный ответ с деталями по каждому полю.
    """
    details = []
    for error in exc.errors():
        # Извлекаем имя поля из loc (location)
        # loc обычно = ("body", "field_name") или ("query", "param")
        field_path = " -> ".join(str(loc) for loc in error.get("loc", []))
        details.append(
            ValidationErrorDetail(
                field=field_path,
                message=error.get("msg", "Неизвестная ошибка"),
                type=error.get("type", "unknown"),
            )
        )

    response = ValidationErrorResponse(details=details)
    return JSONResponse(
        status_code=422,
        content=response.model_dump(),
    )


# ============================================================
# Блок 4: In-memory хранилище пользователей (для тестирования)
# ============================================================

# Потокобезопасный счётчик ID
_user_id_lock = threading.Lock()
_user_id_counter: int = 0

# In-memory «база данных» — словарь {id: данные_пользователя}
db: dict[int, dict] = {}


def _next_user_id() -> int:
    """Генерирует следующий уникальный ID (потокобезопасно)."""
    global _user_id_counter
    with _user_id_lock:
        _user_id_counter += 1
        return _user_id_counter


def reset_users_db() -> None:
    """
    Сбрасывает in-memory хранилище.
    Используется в тестовых фикстурах для изоляции тестов.
    """
    global _user_id_counter
    db.clear()
    with _user_id_lock:
        _user_id_counter = 0


# ============================================================
# Эндпоинты: корневой
# ============================================================

@app.get("/", tags=["Root"])
async def root():
    """Корневой эндпоинт — проверка работоспособности."""
    return {
        "message": "FastAPI Control Work is running!",
        "version": APP_VERSION,
    }


# ============================================================
# Эндпоинты: Блок 1 — Product CRUD
# ============================================================

@app.post("/products", response_model=ProductResponse, status_code=201, tags=["Products"])
def create_product(product: ProductCreate, session: Session = Depends(get_db)):
    """Создать новый продукт в базе данных."""
    db_product = Product(**product.model_dump())
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def get_products(session: Session = Depends(get_db)):
    """Получить список всех продуктов."""
    return session.query(Product).all()


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def get_product(product_id: int, session: Session = Depends(get_db)):
    """Получить продукт по ID. Возвращает 404, если не найден."""
    product = session.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise CustomExceptionA(message=f"Продукт с id={product_id} не найден")
    return product


# ============================================================
# Эндпоинты: Блок 2 — Тестовые эндпоинты для кастомных исключений
# ============================================================

@app.get("/test-error-a", tags=["Errors"])
async def test_error_a(
    item_id: int = Query(default=None, description="ID ресурса для поиска")
):
    """
    Тестовый эндпоинт для CustomExceptionA.
    Если передан item_id == 0 или не передан, выбрасывает исключение «Ресурс не найден».
    """
    if item_id is None or item_id == 0:
        raise CustomExceptionA(message="Ресурс с указанным ID не найден")
    return {"message": f"Ресурс {item_id} найден", "item_id": item_id}


@app.get("/test-error-b", tags=["Errors"])
async def test_error_b(
    role: str = Query(default="guest", description="Роль пользователя")
):
    """
    Тестовый эндпоинт для CustomExceptionB.
    Если роль != 'admin', выбрасывает исключение «Доступ запрещён».
    """
    if role != "admin":
        raise CustomExceptionB(
            message=f"Пользователь с ролью '{role}' не имеет доступа"
        )
    return {"message": "Добро пожаловать, администратор!"}


# ============================================================
# Эндпоинты: Блок 3 — Валидация User
# ============================================================

@app.post("/validate-user", response_model=UserResponse, status_code=201, tags=["Validation"])
async def validate_user(user: UserCreate):
    """
    Принимает JSON с данными пользователя и валидирует их.
    При успехе возвращает данные пользователя (без пароля).
    При ошибке валидации — структурированный ответ 422.
    """
    # Создаём пользователя в in-memory хранилище
    user_id = _next_user_id()
    user_data = {
        "id": user_id,
        "username": user.username,
        "age": user.age,
        "email": user.email,
        "phone": user.phone,
    }
    db[user_id] = user_data
    return UserResponse(**user_data)


# ============================================================
# Эндпоинты: Блок 4 — In-memory CRUD для тестирования
# ============================================================

@app.post("/users", response_model=UserResponse, status_code=201, tags=["Users"])
async def create_user(user: UserCreate):
    """
    Создать пользователя (in-memory).
    Возвращает 201 Created с данными пользователя.
    """
    user_id = _next_user_id()
    user_data = {
        "id": user_id,
        "username": user.username,
        "age": user.age,
        "email": str(user.email),
        "phone": user.phone,
    }
    db[user_id] = user_data
    return UserResponse(**user_data)


@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def get_user(user_id: int):
    """
    Получить пользователя по ID (in-memory).
    Возвращает 200 OK или 404 Not Found.
    """
    if user_id not in db:
        raise CustomExceptionA(
            message=f"Пользователь с id={user_id} не найден"
        )
    return UserResponse(**db[user_id])


@app.delete("/users/{user_id}", status_code=204, tags=["Users"])
async def delete_user(user_id: int):
    """
    Удалить пользователя по ID (in-memory).
    Возвращает 204 No Content или 404 Not Found.
    """
    if user_id not in db:
        raise CustomExceptionA(
            message=f"Пользователь с id={user_id} не найден"
        )
    del db[user_id]
    return None  # 204 — пустое тело ответа
