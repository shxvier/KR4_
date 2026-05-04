# Контрольная работа по FastAPI

Полноценное приложение на FastAPI, охватывающее работу с базой данных (SQLAlchemy + Alembic), кастомную обработку ошибок, валидацию данных (Pydantic) и асинхронное тестирование (pytest + httpx).

---

## 📁 Структура проекта

```
project/
├── app/
│   ├── __init__.py          # Пакет приложения
│   ├── config.py            # Конфигурация (загрузка .env)
│   ├── database.py          # Подключение к БД (SQLAlchemy)
│   ├── exceptions.py        # Кастомные исключения (Блок 2)
│   ├── main.py              # Главный модуль FastAPI
│   ├── models.py            # SQLAlchemy-модели (Блок 1)
│   └── schemas.py           # Pydantic-схемы (Блоки 2, 3)
├── tests/
│   ├── __init__.py
│   └── test_main.py         # Асинхронные тесты (Блок 4)
├── alembic/                 # Директория Alembic (генерируется)
│   ├── versions/            # Файлы миграций
│   └── env.py               # Конфигурация Alembic
├── alembic.ini              # Конфигурация Alembic
├── seed.py                  # Скрипт начальных данных
├── requirements.txt         # Зависимости
├── pytest.ini               # Настройки pytest
├── .env.example             # Пример конфигурации
├── .gitignore               # Игнорируемые файлы
└── README.md                # Этот файл
```

---

## 🚀 Быстрый старт

### 1. Клонирование и настройка окружения

```bash
# Создать виртуальное окружение
python -m venv venv

# Активировать (Windows)
venv\Scripts\activate

# Активировать (Linux/Mac)
source venv/bin/activate
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 3. Настройка переменных окружения

```bash
# Скопировать пример конфигурации
cp .env.example .env
# (на Windows: copy .env.example .env)

# Отредактировать .env при необходимости
```

> ⚠️ **Важно:** файл `.env` добавлен в `.gitignore` и НЕ должен попадать в git-репозиторий!

### 4. Запуск приложения

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: [http://localhost:8000](http://localhost:8000)

Swagger-документация: [http://localhost:8000/docs](http://localhost:8000/docs)

ReDoc-документация: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🗄️ Блок 1: База данных и миграции (Задание 9.1)

### Модель Product

Файл `app/models.py` содержит SQLAlchemy-модель `Product`:

| Поле        | Тип          | Описание                      |
|-------------|--------------|-------------------------------|
| id          | Integer (PK) | Первичный ключ, автоинкремент |
| title       | String(255)  | Название товара               |
| price       | Float        | Цена товара                   |
| count       | Integer      | Количество на складе          |
| description | String(1000) | Описание (добавлено в 2-й миграции) |

### Инициализация Alembic

```bash
# 1. Инициализация Alembic (создаёт папку alembic/ и alembic.ini)
alembic init alembic
```

После инициализации нужно отредактировать файл `alembic/env.py`:

```python
# В начале файла добавить:
from app.database import Base
from app.models import Product  # noqa: F401

# В функции run_migrations_online() заменить target_metadata:
target_metadata = Base.metadata
```

А также в `alembic.ini` указать URL базы данных:

```ini
sqlalchemy.url = sqlite:///./app.db
```

### Первая миграция (без поля description)

> **Примечание:** Для первой миграции нужно временно закомментировать поле `description` в `models.py`.

```bash
# 2. Создать первую миграцию
alembic revision --autogenerate -m "create products table"

# 3. Применить миграцию
alembic upgrade head
```

### Добавление начальных записей

```bash
# Запустить скрипт для добавления двух записей
python seed.py
```

Скрипт `seed.py` добавит две записи:
- **Ноутбук ASUS VivoBook** — 54 990 ₽, 15 шт.
- **Мышь Logitech G502** — 4 990 ₽, 42 шт.

### Вторая миграция — добавление поля `description`

После того как в `models.py` раскомментировано поле `description`:

```bash
# 4. Создать вторую миграцию
alembic revision --autogenerate -m "add description to products"

# 5. Применить миграцию
alembic upgrade head
```

**Обновлённая модель** (после второй миграции):

```python
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    count = Column(Integer, nullable=False, default=0)
    # Поле добавлено во второй миграции:
    description = Column(String(1000), nullable=False, default="", server_default="")
```

---

## ⚠️ Блок 2: Кастомная обработка ошибок (Задание 10.1)

### Кастомные исключения

| Исключение       | Status Code | Описание                          |
|------------------|-------------|-----------------------------------|
| CustomExceptionA | 404         | Ресурс не найден                  |
| CustomExceptionB | 403         | Доступ к ресурсу запрещён         |

### Структура ответа ошибки

Все ошибки возвращаются в единой структуре `ErrorResponse`:

```json
{
    "success": false,
    "status_code": 404,
    "error_type": "CustomExceptionA",
    "message": "Ресурс с указанным ID не найден"
}
```

### Тестовые эндпоинты

- **`GET /test-error-a?item_id=0`** — вызывает `CustomExceptionA` (404)
- **`GET /test-error-b?role=guest`** — вызывает `CustomExceptionB` (403)
- **`GET /test-error-b?role=admin`** — возвращает успешный ответ

---

## ✅ Блок 3: Валидация данных (Задание 10.2)

### Модель User

| Поле     | Тип             | Ограничения                    |
|----------|-----------------|--------------------------------|
| username | str             | min_length=1                   |
| age      | conint          | gt=18 (строго больше 18)       |
| email    | EmailStr        | Валидный email                 |
| password | constr          | min_length=8, max_length=16    |
| phone    | Optional[str]   | По умолчанию "Unknown"        |

### Эндпоинт

```bash
POST /validate-user
Content-Type: application/json

{
    "username": "ivan_petrov",
    "age": 25,
    "email": "ivan@example.com",
    "password": "SecureP@ss1",
    "phone": "+7-999-123-45-67"
}
```

### Ответ при ошибке валидации (422)

```json
{
    "success": false,
    "status_code": 422,
    "error_type": "ValidationError",
    "message": "Ошибка валидации входных данных",
    "details": [
        {
            "field": "body -> age",
            "message": "Input should be greater than 18",
            "type": "greater_than"
        }
    ]
}
```

---

## 🧪 Блок 4: Асинхронное тестирование (Задания 11.1, 11.2)

### Запуск тестов

```bash
# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск конкретного файла
pytest tests/test_main.py -v
```

### Тест-кейсы (5 штук)

| #  | Тест-кейс                              | Ожидаемый результат |
|----|----------------------------------------|---------------------|
| 1  | Успешное создание пользователя         | 201 Created         |
| 2  | Успешное получение пользователя        | 200 OK              |
| 3  | Получение несуществующего пользователя | 404 Not Found       |
| 4  | Успешное удаление пользователя         | 204 No Content      |
| 5  | Повторное удаление пользователя        | 404 Not Found       |

### Используемые инструменты

- **pytest** + **pytest-asyncio** — асинхронный фреймворк тестирования
- **httpx.AsyncClient** + **ASGITransport** — HTTP-клиент для тестирования без Uvicorn
- **Faker** — генерация реалистичных тестовых данных (имя, email, телефон)
- **Фикстура `clean_db`** — автоматическая очистка in-memory хранилища между тестами

---

## 📋 Полный список эндпоинтов

| Метод  | URL               | Описание                        | Статус-коды      |
|--------|--------------------|---------------------------------|------------------|
| GET    | /                  | Проверка работоспособности      | 200              |
| POST   | /products          | Создать продукт                 | 201              |
| GET    | /products          | Список всех продуктов           | 200              |
| GET    | /products/{id}     | Получить продукт по ID          | 200, 404         |
| GET    | /test-error-a      | Тест CustomExceptionA           | 200, 404         |
| GET    | /test-error-b      | Тест CustomExceptionB           | 200, 403         |
| POST   | /validate-user     | Валидация данных пользователя   | 201, 422         |
| POST   | /users             | Создать пользователя            | 201, 422         |
| GET    | /users/{id}        | Получить пользователя           | 200, 404         |
| DELETE | /users/{id}        | Удалить пользователя            | 204, 404         |
