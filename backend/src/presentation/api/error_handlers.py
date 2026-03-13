from datetime import UTC, datetime
from typing import Any

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.presentation.api.exceptions import BaseError, ErrorCode


def _build_response(code: ErrorCode, message: str, path: str) -> dict[str, Any]:
    return {
        "code": code,
        "message": message,
        "timestamp": datetime.now(tz=UTC).isoformat(),
        "path": path,
    }


async def base_error_handler(request: Request, exc: BaseError) -> JSONResponse:
    response = _build_response(exc.code, exc.message, request.url.path)
    if exc.details:
        response["details"] = exc.details
    return JSONResponse(status_code=exc.status_code, content=response)


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    response = _build_response(ErrorCode.VALIDATION_ERROR, "Validation error", request.url.path)
    field_errors: list[dict[str, Any]] = []
    for error in exc.errors():
        field_error: dict[str, Any] = {
            "field": ".".join(str(part) for part in error["loc"][1:]),
            "issue": error["msg"],
        }
        field_errors.append(field_error)
    response["fieldErrors"] = field_errors
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=response)
