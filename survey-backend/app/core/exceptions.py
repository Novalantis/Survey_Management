"""Custom exceptions and FastAPI exception handlers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# ── Base exception ───────────────────────────────────────────────────────────


class SurveyAppException(Exception):
    def __init__(
        self,
        status_code: int = 500,
        message: str = "Internal server error",
        code: str = "INTERNAL_ERROR",
        details: list[Any] | None = None,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.code = code
        self.details = details
        super().__init__(self.message)


# ── Concrete exceptions ─────────────────────────────────────────────────────


class AuthenticationError(SurveyAppException):
    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(status_code=401, message=message, code="UNAUTHORIZED")


class PermissionDeniedError(SurveyAppException):
    def __init__(self, message: str = "Permission denied") -> None:
        super().__init__(status_code=403, message=message, code="FORBIDDEN")


class ResourceNotFoundError(SurveyAppException):
    def __init__(self, resource_name: str, resource_id: Any) -> None:
        super().__init__(
            status_code=404,
            message=f"{resource_name} with id '{resource_id}' not found",
            code="NOT_FOUND",
        )


class DuplicateResourceError(SurveyAppException):
    def __init__(self, message: str = "Resource already exists") -> None:
        super().__init__(status_code=409, message=message, code="CONFLICT")


class ValidationError(SurveyAppException):
    def __init__(self, errors: list[Any]) -> None:
        super().__init__(
            status_code=422,
            message="Validation failed",
            code="VALIDATION_ERROR",
            details=errors,
        )


class BusinessRuleError(SurveyAppException):
    def __init__(self, message: str) -> None:
        super().__init__(
            status_code=422, message=message, code="BUSINESS_RULE_VIOLATION"
        )


class StorageError(SurveyAppException):
    def __init__(self, message: str = "Storage operation failed") -> None:
        super().__init__(status_code=500, message=message, code="STORAGE_ERROR")


# ── Error response builder ──────────────────────────────────────────────────


def _error_body(code: str, message: str, details: Any = None) -> dict:
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ── Register handlers ───────────────────────────────────────────────────────


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SurveyAppException)
    async def survey_app_exception_handler(
        _request: Request, exc: SurveyAppException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code, exc.message, exc.details),
        )

    @app.exception_handler(404)
    async def not_found_handler(_request: Request, _exc: Any) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content=_error_body("NOT_FOUND", "The requested resource was not found"),
        )

    @app.exception_handler(500)
    async def internal_error_handler(_request: Request, exc: Any) -> JSONResponse:
        import logging
        import traceback
        logger = logging.getLogger("app.main")
        logger.exception("Internal Server Error: %s", exc)
        
        # In development, return the actual error detail to the frontend
        error_detail = f"{type(exc).__name__}: {str(exc)}"
        if hasattr(exc, "__dict__"):
             logger.error("Exception dict: %s", exc.__dict__)
             
        return JSONResponse(
            status_code=500,
            content=_error_body(
                "INTERNAL_ERROR", 
                f"DEBUG ERROR: {error_detail}", 
                details=traceback.format_exc().split('\n')
            ),
        )
