from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from src.domain.common.exceptions import BaseDomainError
from src.infrastructure.di.container import create_container
from src.infrastructure.s3.engine import init_s3
from src.presentation.api.error_handlers import (
    base_error_handler,
    domain_error_handler,
    validation_error_handler,
)
from src.presentation.api.exceptions import BaseError
from src.presentation.api.routes.v1 import v1_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    _ = app
    await init_s3()
    yield

def create_app() -> FastAPI:
    application = FastAPI(root_path="/api", debug=True, lifespan=lifespan)

    application.add_exception_handler(BaseError, base_error_handler)  # pyright: ignore[reportArgumentType]
    application.add_exception_handler(BaseDomainError, domain_error_handler)  # pyright: ignore[reportArgumentType]
    application.add_exception_handler(RequestValidationError, validation_error_handler)  # pyright: ignore[reportArgumentType]

    application.include_router(v1_router)

    return application


app = create_app()
container = create_container()
setup_dishka(container, app)
