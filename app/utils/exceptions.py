"""
app/utils/exceptions.py — Custom exception hierarchy and FastAPI exception handlers.
"""

from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse

from app.utils.logger import logger


class AppBaseError(Exception):
    """Root exception for all application errors."""

    status_code: int = 500
    detail: str = "An unexpected error occurred."

    def __init__(self, detail: str | None = None, status_code: int | None = None):
        self.detail = detail or self.__class__.detail
        if status_code:
            self.status_code = status_code
        super().__init__(self.detail)


class NotFoundError(AppBaseError):
    status_code = 404
    detail = "Resource not found."


class ValidationError(AppBaseError):
    status_code = 422
    detail = "Validation failed."


class DatabaseError(AppBaseError):
    status_code = 503
    detail = "Database operation failed."


class DataNotReadyError(AppBaseError):
    status_code = 503
    detail = "Data not yet loaded. Run sample_data_generator.py first."


# ── FastAPI handlers ──────────────────────────────────────────────────────────

async def app_exception_handler(request: Request, exc: AppBaseError) -> JSONResponse:
    logger.warning(f"AppError [{exc.status_code}] {request.url} → {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "detail": exc.detail},
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Unhandled exception on {request.url}")
    return JSONResponse(
        status_code=500,
        content={"error": "InternalServerError", "detail": "An unexpected error occurred."},
    )
