from dishka import AsyncContainer, make_async_container

from src.infrastructure.di.providers import (
    AuthUseCaseProvider,
    BootstrapProvider,
    ConfigProvider,
    InteractionUseCaseProvider,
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
        BootstrapProvider(),
        ConfigProvider(),
        AuthUseCaseProvider(),
        InteractionUseCaseProvider(),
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
