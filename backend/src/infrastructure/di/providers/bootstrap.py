from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.application.interfaces.password_hasher import PasswordHasher
from src.domain.recommendation.interfaces.ml_service import MLService
from src.infrastructure.bootstrap import DemoUsersSeeder
from src.infrastructure.config.settings import Settings


class BootstrapProvider(Provider):
    scope = Scope.APP

    @provide
    def provide_demo_users_seeder(
        self,
        settings: Settings,
        sessionmaker: async_sessionmaker[AsyncSession],
        password_hasher: PasswordHasher,
        ml_service: MLService,
    ) -> DemoUsersSeeder:
        return DemoUsersSeeder(
            settings=settings,
            sessionmaker=sessionmaker,
            password_hasher=password_hasher,
            ml_service=ml_service,
        )
