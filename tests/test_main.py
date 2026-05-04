"""
Асинхронные тесты для FastAPI-приложения (Задания 11.1 и 11.2).

Используемые инструменты:
  - pytest + pytest-asyncio — фреймворк для асинхронного тестирования
  - httpx.AsyncClient + ASGITransport — HTTP-клиент для тестирования без Uvicorn
  - Faker — генерация реалистичных тестовых данных

Тест-кейсы (5 штук):
  1. Успешное создание пользователя (201) и проверка структуры ответа
  2. Успешное получение пользователя (200)
  3. Попытка получить несуществующего пользователя (404)
  4. Успешное удаление пользователя (204)
  5. Повторное удаление того же пользователя (404)
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from faker import Faker

from app.main import app, reset_users_db

# Инициализация Faker для генерации реалистичных данных
fake = Faker("ru_RU")  # Русская локаль для реалистичности


# ============================================================
# Фикстуры
# ============================================================

@pytest.fixture(autouse=True)
def clean_db():
    """
    Фикстура для очистки in-memory словаря db до и после каждого теста.
    autouse=True — применяется автоматически ко всем тестам в модуле.
    Гарантирует полную изоляцию состояния между тестами.
    """
    # Setup: очищаем перед тестом
    reset_users_db()
    yield
    # Teardown: очищаем после теста
    reset_users_db()


@pytest_asyncio.fixture
async def client():
    """
    Асинхронная фикстура: создаёт httpx.AsyncClient
    с ASGITransport для тестирования FastAPI-приложения
    напрямую (без запуска Uvicorn-сервера).
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.fixture
def user_data() -> dict:
    """
    Фикстура для генерации реалистичных данных пользователя
    с помощью библиотеки Faker.
    """
    return {
        "username": fake.user_name(),
        "age": fake.random_int(min=19, max=80),
        "email": fake.email(),
        "password": fake.password(length=12),
        "phone": fake.phone_number(),
    }


# ============================================================
# Тест-кейсы
# ============================================================

@pytest.mark.asyncio
async def test_create_user_success(client: AsyncClient, user_data: dict):
    """
    Тест-кейс 1: Успешное создание пользователя.
    
    Проверяет:
      - HTTP-статус 201 Created
      - Наличие поля 'id' в ответе
      - Совпадение username, age, email, phone с отправленными данными
      - Отсутствие пароля в ответе (безопасность)
    """
    response = await client.post("/users", json=user_data)

    # Проверяем статус код
    assert response.status_code == 201, (
        f"Ожидался статус 201, получен {response.status_code}"
    )

    data = response.json()

    # Проверяем структуру ответа
    assert "id" in data, "Ответ должен содержать поле 'id'"
    assert isinstance(data["id"], int), "Поле 'id' должно быть целым числом"
    assert data["username"] == user_data["username"]
    assert data["age"] == user_data["age"]
    assert data["email"] == user_data["email"]
    assert data["phone"] == user_data["phone"]

    # Пароль НЕ должен возвращаться в ответе
    assert "password" not in data, "Пароль не должен возвращаться в ответе!"


@pytest.mark.asyncio
async def test_get_user_success(client: AsyncClient, user_data: dict):
    """
    Тест-кейс 2: Успешное получение пользователя по ID.
    
    Проверяет:
      - Сначала создаёт пользователя (POST /users)
      - Затем запрашивает его по ID (GET /users/{id})
      - HTTP-статус 200 OK
      - Данные совпадают с созданными
    """
    # Создаём пользователя
    create_response = await client.post("/users", json=user_data)
    created_user = create_response.json()
    user_id = created_user["id"]

    # Получаем пользователя по ID
    response = await client.get(f"/users/{user_id}")

    assert response.status_code == 200, (
        f"Ожидался статус 200, получен {response.status_code}"
    )

    data = response.json()
    assert data["id"] == user_id
    assert data["username"] == user_data["username"]
    assert data["age"] == user_data["age"]
    assert data["email"] == user_data["email"]


@pytest.mark.asyncio
async def test_get_nonexistent_user(client: AsyncClient):
    """
    Тест-кейс 3: Попытка получить несуществующего пользователя.
    
    Проверяет:
      - GET /users/99999 (заведомо несуществующий ID)
      - HTTP-статус 404 Not Found
      - Ответ содержит структуру ErrorResponse
    """
    response = await client.get("/users/99999")

    assert response.status_code == 404, (
        f"Ожидался статус 404, получен {response.status_code}"
    )

    data = response.json()
    assert data["success"] is False
    assert data["status_code"] == 404
    assert "error_type" in data
    assert "message" in data


@pytest.mark.asyncio
async def test_delete_user_success(client: AsyncClient, user_data: dict):
    """
    Тест-кейс 4: Успешное удаление пользователя.
    
    Проверяет:
      - Создаёт пользователя (POST /users)
      - Удаляет его (DELETE /users/{id})
      - HTTP-статус 204 No Content
      - Тело ответа пустое
    """
    # Создаём пользователя
    create_response = await client.post("/users", json=user_data)
    created_user = create_response.json()
    user_id = created_user["id"]

    # Удаляем пользователя
    response = await client.delete(f"/users/{user_id}")

    assert response.status_code == 204, (
        f"Ожидался статус 204, получен {response.status_code}"
    )

    # Тело ответа должно быть пустым (No Content)
    assert response.text == "" or response.content == b""


@pytest.mark.asyncio
async def test_delete_user_twice(client: AsyncClient, user_data: dict):
    """
    Тест-кейс 5: Повторное удаление того же пользователя.
    
    Проверяет:
      - Создаёт пользователя
      - Удаляет его (204)
      - Пытается удалить повторно → 404
      - Ответ содержит структуру ErrorResponse
    """
    # Создаём пользователя
    create_response = await client.post("/users", json=user_data)
    created_user = create_response.json()
    user_id = created_user["id"]

    # Первое удаление — успешно (204)
    first_delete = await client.delete(f"/users/{user_id}")
    assert first_delete.status_code == 204

    # Повторное удаление — ошибка (404)
    second_delete = await client.delete(f"/users/{user_id}")
    assert second_delete.status_code == 404, (
        f"Ожидался статус 404 при повторном удалении, получен {second_delete.status_code}"
    )

    data = second_delete.json()
    assert data["success"] is False
    assert data["status_code"] == 404
    assert "message" in data
