from datetime import UTC, datetime, timedelta

from src.application.commands.user.authenticate.dto import AuthenticateInput, AuthenticateOutput
from src.application.interfaces.password_hasher import PasswordHasher
from src.application.interfaces.token_service import TokenService
from src.application.interfaces.uow import UnitOfWork
from src.domain.user.entities.refresh_token import RefreshToken
from src.domain.user.exceptions import InvalidCredentialsError, UserNotFoundError


class AuthenticateUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        access_token_expire_seconds: int,
        refresh_token_expire_days: int,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._access_token_expire_seconds = access_token_expire_seconds
        self._refresh_token_expire_days = refresh_token_expire_days

    async def execute(self, dto: AuthenticateInput) -> AuthenticateOutput:
        async with self._uow as uow:
            user = await uow.users.get_by_email(dto.email)
            if user is None:
                msg = "User not found"
                raise UserNotFoundError(msg)

            is_valid = self._password_hasher.verify(dto.password, user.hashed_password)
            if not is_valid:
                msg = "Invalid credentials"
                raise InvalidCredentialsError(msg)

            access_token_delta = timedelta(seconds=self._access_token_expire_seconds)
            refresh_token_delta = timedelta(days=self._refresh_token_expire_days)

            access_token = self._token_service.create_access_token(
                user.id, access_token_delta
            )
            refresh_token = self._token_service.create_refresh_token(
                user.id, refresh_token_delta
            )

            expires_at = datetime.now(UTC) + refresh_token_delta
            refresh_token_entity = RefreshToken(
                user_id=user.id,
                token_hash=refresh_token,
                expires_at=expires_at,
            )

            if dto.android_push_token is not None:
                user.update_android_push_token(dto.android_push_token)
                await uow.users.update(user)

            await uow.refresh_tokens.add(refresh_token_entity)
            await uow.commit()

        return AuthenticateOutput(
            access_token=access_token,
            refresh_token=refresh_token,
            user_id=user.id.value,
            first_name=user.first_name,
            second_name=user.second_name,
            email=user.email,
            description=user.description,
            photo_file_keys=user.photo_file_keys,
        )
