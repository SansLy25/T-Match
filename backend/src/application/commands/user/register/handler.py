from datetime import UTC, datetime, timedelta

from src.application.commands.user.register.dto import RegisterUserInput, RegisterUserOutput
from src.application.interfaces.password_hasher import PasswordHasher
from src.application.interfaces.token_service import TokenService
from src.application.interfaces.transaction_provider import TransactionProvider
from src.application.interfaces.uow import UnitOfWork
from src.domain.recommendation.interfaces.ml_service import MLService
from src.domain.user.entities.refresh_token import RefreshToken
from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId
from uuid6 import uuid7


class RegisterUserUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        access_token_expire_seconds: int,
        refresh_token_expire_days: int,
        transaction_provider: TransactionProvider,
        ml_service: MLService,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._access_token_expire_seconds = access_token_expire_seconds
        self._refresh_token_expire_days = refresh_token_expire_days
        self._transaction_provider = transaction_provider
        self._ml_service = ml_service

    async def execute(self, dto: RegisterUserInput) -> RegisterUserOutput:
        hashed_password = self._password_hasher.hash(dto.password)

        user = User(
            id=UserId(uuid7()),
            first_name=dto.first_name,
            age=dto.age,
            city=dto.city,
            second_name=dto.second_name,
            gender=dto.gender,
            in_bank_id=dto.in_bank_id,
            email=dto.email,
            public_key=dto.public_key,
            description=dto.description,
            photo_file_keys=dto.photo_file_keys,
            android_push_token=None,
            hashed_password=hashed_password,
        )

        access_token_delta = timedelta(seconds=self._access_token_expire_seconds)
        refresh_token_delta = timedelta(days=self._refresh_token_expire_days)

        expires_at = datetime.now(UTC) + refresh_token_delta

        async with self._uow as uow:
            await uow.users.add(user)
            await uow.flush()

            access_token = self._token_service.create_access_token(
                user.id, access_token_delta
            )
            refresh_token = self._token_service.create_refresh_token(
                user.id, refresh_token_delta
            )

            refresh_token_entity = RefreshToken(
                user_id=user.id,
                token_hash=refresh_token,
                expires_at=expires_at,
            )

            await uow.refresh_tokens.add(refresh_token_entity)
            await uow.commit()

        await self._register_user_in_ml(user)

        return RegisterUserOutput(
            access_token=access_token,
            refresh_token=refresh_token,
            user_id=user.id.value,
            first_name=user.first_name,
            second_name=user.second_name,
            email=user.email,
            public_key=user.public_key,
            description=user.description,
            photo_file_keys=user.photo_file_keys,
        )

    async def _register_user_in_ml(self, user: User) -> None:
        transactions = await self._transaction_provider.get_transactions_for_bank_id(user.in_bank_id)
        await self._ml_service.register_user(user, transactions)
