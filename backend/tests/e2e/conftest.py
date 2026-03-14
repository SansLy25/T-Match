import asyncio
import os
from dataclasses import dataclass
from pathlib import Path

import pytest
from dishka import Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.domain.common.exceptions import BaseDomainError
from src.domain.recommendation.interfaces.ml_service import MLRecommendation, MLRecommendationResult, MLService
from src.domain.user.entities.transaction import Transaction
from src.domain.user.entities.user import User
from src.infrastructure.config.settings import Settings
from src.infrastructure.di.providers import (
    AuthUseCaseProvider,
    InteractionUseCaseProvider,
    PasswordHasherProvider,
    PostgresProvider,
    QueryProvider,
    RecommendationUseCaseProvider,
    S3Provider,
    TokenServiceProvider,
    TransactionIntegrationProvider,
    UnitOfWorkProvider,
)
from src.presentation.api.error_handlers import (
    base_error_handler,
    domain_error_handler,
    validation_error_handler,
)
from src.presentation.api.exceptions import BaseError
from src.presentation.api.routes.v1 import v1_router


@dataclass
class RegisterMLCall:
    user: User
    transactions: list[Transaction]


class MockMLService(MLService):
    def __init__(self) -> None:
        self.register_calls: list[RegisterMLCall] = []
        self.recommendations_by_user: dict[str, list[MLRecommendation]] = {}
        self.available = True

    async def register_user(self, user: User, transactions: list[Transaction]) -> None:
        self.register_calls.append(RegisterMLCall(user=user, transactions=transactions))

    async def ingest_transactions(self, in_bank_id: str, transactions: list[Transaction]) -> None:
        _ = (in_bank_id, transactions)

    async def get_recommendations(self, in_bank_id: str, top_k: int) -> MLRecommendationResult:
        return MLRecommendationResult(
            used=self.available,
            recommendations=self.recommendations_by_user.get(in_bank_id, [])[:top_k],
        )


class TestConfigProvider(Provider):
    scope = Scope.APP

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self._settings = settings

    @provide
    def get_settings(self) -> Settings:
        return self._settings


class TestMLProvider(Provider):
    scope = Scope.APP

    def __init__(self, ml_service: MockMLService) -> None:
        super().__init__()
        self._ml_service = ml_service

    @provide
    def get_ml_service(self) -> MLService:
        return self._ml_service


def _make_settings() -> Settings:
    os.environ.setdefault("POSTGRES_HOST", "localhost")
    os.environ.setdefault("POSTGRES_PORT", "5433")
    os.environ.setdefault("POSTGRES_USER", "postgres")
    os.environ.setdefault("POSTGRES_PASSWORD", "postgres")
    os.environ.setdefault("POSTGRES_DB", "postgres")
    os.environ.setdefault("MINIO_ENDPOINT", "http://localhost:9000")
    os.environ.setdefault("MINIO_ROOT_USER", "minioadmin")
    os.environ.setdefault("MINIO_ROOT_PASSWORD", "minioadmin")
    os.environ.setdefault("MINIO_BUCKET", "files")
    os.environ.setdefault("MINIO_HOST", "http://localhost:9000")
    os.environ.setdefault("HOST_NAME", "http://localhost:8080")
    os.environ.setdefault("ML_SERVICE_URL", "http://mocked-ml.local")
    return Settings()


def _create_test_app(settings: Settings, ml_service: MockMLService) -> tuple[FastAPI, object]:
    app = FastAPI(root_path="/api", debug=True)
    app.add_exception_handler(BaseError, base_error_handler)  # pyright: ignore[reportArgumentType]
    app.add_exception_handler(BaseDomainError, domain_error_handler)  # pyright: ignore[reportArgumentType]
    app.add_exception_handler(RequestValidationError, validation_error_handler)  # pyright: ignore[reportArgumentType]
    app.include_router(v1_router)

    container = make_async_container(
        TestConfigProvider(settings),
        AuthUseCaseProvider(),
        InteractionUseCaseProvider(),
        PasswordHasherProvider(),
        PostgresProvider(),
        QueryProvider(),
        RecommendationUseCaseProvider(),
        S3Provider(),
        TestMLProvider(ml_service),
        TokenServiceProvider(),
        TransactionIntegrationProvider(),
        UnitOfWorkProvider(),
    )
    setup_dishka(container, app)
    return app, container


def _upgrade_db() -> None:
    from alembic import command
    from alembic.config import Config

    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    command.upgrade(config, "head")


async def _schema_exists(settings: Settings) -> bool:
    engine = create_async_engine(settings.database_url.get_secret_value())
    async with engine.connect() as connection:
        result = await connection.execute(
            text(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                  AND table_name IN ('users', 'refresh_tokens', 'viewed_profiles', 'user_actions', 'user_reports')
                """
            )
        )
        table_names = {row[0] for row in result}
    await engine.dispose()
    return table_names == {
        "users",
        "refresh_tokens",
        "viewed_profiles",
        "user_actions",
        "user_reports",
    }


async def _reset_db(settings: Settings) -> None:
    engine = create_async_engine(settings.database_url.get_secret_value())
    async with engine.begin() as connection:
        await connection.execute(
            text(
                """
                TRUNCATE TABLE
                    user_reports,
                    user_actions,
                    viewed_profiles,
                    refresh_tokens,
                    users
                RESTART IDENTITY CASCADE
                """
            )
        )
    await engine.dispose()


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    settings = _make_settings()
    if not asyncio.run(_schema_exists(settings)):
        _upgrade_db()
    return settings


@pytest.fixture
def mock_ml_service() -> MockMLService:
    return MockMLService()


@pytest.fixture
def client(test_settings: Settings, mock_ml_service: MockMLService) -> TestClient:
    asyncio.run(_reset_db(test_settings))
    app, container = _create_test_app(test_settings, mock_ml_service)

    with TestClient(app) as test_client:
        yield test_client

    asyncio.run(container.close())
