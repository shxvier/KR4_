"""
Кастомные исключения и их обработчики (Задание 10.1).

CustomExceptionA — ресурс не найден (404).
CustomExceptionB — недостаточно прав / бизнес-логика (403).
"""

from fastapi import Request
from fastapi.responses import JSONResponse

from app.schemas import ErrorResponse


# ============================================================
# Классы кастомных исключений
# ============================================================

class CustomExceptionA(Exception):
    """
    Исключение A: ресурс не найден.
    HTTP-статус: 404 Not Found.
    """
    def __init__(self, message: str = "Запрашиваемый ресурс не найден"):
        self.message = message
        self.status_code = 404
        super().__init__(self.message)


class CustomExceptionB(Exception):
    """
    Исключение B: доступ запрещён / бизнес-ошибка.
    HTTP-статус: 403 Forbidden.
    """
    def __init__(self, message: str = "Доступ к ресурсу запрещён"):
        self.message = message
        self.status_code = 403
        super().__init__(self.message)


# ============================================================
# Обработчики исключений (регистрируются в main.py)
# ============================================================

async def handle_custom_exception_a(request: Request, exc: CustomExceptionA) -> JSONResponse:
    """
    Обработчик CustomExceptionA.
    Форматирует ответ в единую структуру ErrorResponse.
    """
    error = ErrorResponse(
        status_code=exc.status_code,
        error_type="CustomExceptionA",
        message=exc.message,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error.model_dump(),
    )


async def handle_custom_exception_b(request: Request, exc: CustomExceptionB) -> JSONResponse:
    """
    Обработчик CustomExceptionB.
    Форматирует ответ в единую структуру ErrorResponse.
    """
    error = ErrorResponse(
        status_code=exc.status_code,
        error_type="CustomExceptionB",
        message=exc.message,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error.model_dump(),
    )
