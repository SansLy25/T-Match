from src.domain.chat.exceptions import ChatAccessDeniedError, ChatNotFoundError
from datetime import UTC, datetime
from typing import Any

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.domain.common.exceptions import AlreadyExistsError, BaseDomainError
from src.domain.interaction.exceptions import UserInteractionRestrictedError
from src.domain.user.exceptions import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    UserNotFoundError,
)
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


async def domain_error_handler(request: Request, exc: BaseDomainError) -> JSONResponse:
    if isinstance(exc, UserNotFoundError):
        status_code = status.HTTP_404_NOT_FOUND
        code = ErrorCode.NOT_FOUND
    elif isinstance(exc, ChatNotFoundError):
        status_code = status.HTTP_404_NOT_FOUND
        code = ErrorCode.NOT_FOUND
    elif isinstance(exc, AlreadyExistsError):
        status_code = status.HTTP_409_CONFLICT
        code = ErrorCode.CONFLICT
    elif isinstance(exc, (InvalidCredentialsError, InvalidRefreshTokenError)):
        status_code = status.HTTP_401_UNAUTHORIZED
        code = ErrorCode.UNAUTHORIZED
    elif isinstance(exc, ChatAccessDeniedError):
        status_code = status.HTTP_403_FORBIDDEN
        code = ErrorCode.FORBIDDEN
    elif isinstance(exc, UserInteractionRestrictedError):
        status_code = status.HTTP_403_FORBIDDEN
        code = ErrorCode.FORBIDDEN
    else:
        status_code = status.HTTP_400_BAD_REQUEST
        code = ErrorCode.BAD_REQUEST

    response = _build_response(code, exc.message, request.url.path)
    return JSONResponse(status_code=status_code, content=response)
