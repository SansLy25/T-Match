import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from src.domain.common.exceptions import BaseDomainError
from src.infrastructure.bootstrap import DemoUsersSeeder
from src.infrastructure.di.container import create_container
from src.infrastructure.s3.engine import init_s3
from src.presentation.api.error_handlers import (
    base_error_handler,
    domain_error_handler,
    validation_error_handler,
)
from src.presentation.api.exceptions import BaseError
from src.presentation.api.routes.v1 import v1_router
from prometheus_fastapi_instrumentator import Instrumentator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    force=True,
)


def create_app(container: AsyncContainer) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        _ = app
        await init_s3()
        demo_users_seeder = await container.get(DemoUsersSeeder)
        await demo_users_seeder.seed_if_needed()
        yield

    application = FastAPI(root_path="/api", debug=True, lifespan=lifespan)

    Instrumentator().instrument(application).expose(application, include_in_schema=False)

    application.add_exception_handler(BaseError, base_error_handler)  # pyright: ignore[reportArgumentType]
    application.add_exception_handler(BaseDomainError, domain_error_handler)  # pyright: ignore[reportArgumentType]
    application.add_exception_handler(RequestValidationError, validation_error_handler)  # pyright: ignore[reportArgumentType]

    application.include_router(v1_router)

    return application


container = create_container()
app = create_app(container)
setup_dishka(container, app)
