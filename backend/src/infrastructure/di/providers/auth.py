from dishka import Provider, Scope, provide

from src.application.commands.user.authenticate.handler import AuthenticateUsecase
from src.application.commands.user.refresh_token.handler import RefreshTokenUsecase
from src.application.commands.user.register.handler import RegisterUserUsecase
from src.application.commands.user.update_android_push_token.handler import UpdateAndroidPushTokenUsecase
from src.application.commands.user.update_profile.handler import UpdateProfileUsecase
from src.application.interfaces.password_hasher import PasswordHasher
from src.application.interfaces.token_service import TokenService
from src.application.interfaces.transaction_provider import TransactionProvider
from src.domain.recommendation.interfaces.ml_service import MLService
from src.infrastructure.auth.password_hasher import Argon2PasswordHasher
from src.infrastructure.auth.token_service import JWTTokenService
from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class PasswordHasherProvider(Provider):
    scope = Scope.APP

    @provide
    def get_password_hasher(self) -> PasswordHasher:
        return Argon2PasswordHasher()


class TokenServiceProvider(Provider):
    scope = Scope.APP

    @provide
    def get_token_service(self, settings: Settings) -> TokenService:
        return JWTTokenService(
            secret=settings.JWT_SECRET.get_secret_value(),
            algorithm=settings.JWT_ALGORITHM,
        )


class AuthUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def get_authenticate_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        settings: Settings,
    ) -> AuthenticateUsecase:
        return AuthenticateUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=settings.ACCESS_TOKEN_EXPIRE_SECONDS,
            refresh_token_expire_days=settings.REFRESH_TOKEN_EXPIRE_DAYS,
        )

    @provide
    def get_refresh_token_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        token_service: TokenService,
        settings: Settings,
    ) -> RefreshTokenUsecase:
        return RefreshTokenUsecase(
            uow=uow,
            token_service=token_service,
            access_token_expire_seconds=settings.ACCESS_TOKEN_EXPIRE_SECONDS,
            refresh_token_expire_days=settings.REFRESH_TOKEN_EXPIRE_DAYS,
        )

    @provide
    def get_register_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        settings: Settings,
        transaction_provider: TransactionProvider,
        ml_service: MLService,
    ) -> RegisterUserUsecase:
        return RegisterUserUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=settings.ACCESS_TOKEN_EXPIRE_SECONDS,
            refresh_token_expire_days=settings.REFRESH_TOKEN_EXPIRE_DAYS,
            transaction_provider=transaction_provider,
            ml_service=ml_service,
        )

    @provide
    def get_update_profile_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
    ) -> UpdateProfileUsecase:
        return UpdateProfileUsecase(uow=uow)

    @provide
    def get_update_android_push_token_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
    ) -> UpdateAndroidPushTokenUsecase:
        return UpdateAndroidPushTokenUsecase(uow=uow)
