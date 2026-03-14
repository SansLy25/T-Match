from dishka import AsyncContainer, make_async_container

from src.infrastructure.di.providers import (
    AuthUseCaseProvider,
    ConfigProvider,
    MLServiceProvider,
    PasswordHasherProvider,
    PostgresProvider,
    QueryProvider,
    RecommendationUseCaseProvider,
    S3Provider,
    TokenServiceProvider,
    TransactionIntegrationProvider,
    UnitOfWorkProvider,
)


def create_container() -> AsyncContainer:
    return make_async_container(
        ConfigProvider(),
        AuthUseCaseProvider(),
        MLServiceProvider(),
        PasswordHasherProvider(),
        PostgresProvider(),
        QueryProvider(),
        RecommendationUseCaseProvider(),
        S3Provider(),
        TokenServiceProvider(),
        TransactionIntegrationProvider(),
        UnitOfWorkProvider(),
    )
