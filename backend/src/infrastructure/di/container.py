from dishka import AsyncContainer, make_async_container

from src.infrastructure.di.providers import (
    AuthUseCaseProvider,
    BootstrapProvider,
    ChatUseCaseProvider,
    ConfigProvider,
    InteractionUseCaseProvider,
    MLServiceProvider,
    NotificationProvider,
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
        ChatUseCaseProvider(),
        InteractionUseCaseProvider(),
        MLServiceProvider(),
        NotificationProvider(),
        PasswordHasherProvider(),
        PostgresProvider(),
        QueryProvider(),
        RecommendationUseCaseProvider(),
        S3Provider(),
        TokenServiceProvider(),
        TransactionIntegrationProvider(),
        UnitOfWorkProvider(),
    )
