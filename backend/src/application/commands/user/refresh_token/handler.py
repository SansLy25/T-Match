from datetime import UTC, datetime, timedelta

from src.application.commands.user.refresh_token.dto import RefreshTokenInput, RefreshTokenOutput
from src.application.interfaces.token_service import TokenService
from src.application.interfaces.uow import UnitOfWork
from src.domain.user.entities.refresh_token import RefreshToken
from src.domain.user.exceptions import InvalidRefreshTokenError, UserNotFoundError


class RefreshTokenUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        token_service: TokenService,
        access_token_expire_seconds: int,
        refresh_token_expire_days: int,
    ) -> None:
        self._uow = uow
        self._token_service = token_service
        self._access_token_expire_seconds = access_token_expire_seconds
        self._refresh_token_expire_days = refresh_token_expire_days

    async def execute(self, dto: RefreshTokenInput) -> RefreshTokenOutput:
        user_id = self._token_service.verify_refresh_token(dto.refresh_token)
        if user_id is None:
            msg = "Invalid refresh token format or expired"
            raise InvalidRefreshTokenError(msg)

        async with self._uow as uow:
            token_entity = await uow.refresh_tokens.get_by_token_hash(dto.refresh_token)
            if token_entity is None or token_entity.is_revoked:
                msg = "Token is invalid or revoked"
                raise InvalidRefreshTokenError(msg)

            if token_entity.expires_at < datetime.now(UTC):
                msg = "Token has expired"
                raise InvalidRefreshTokenError(msg)

            user = await uow.users.get_by_id(user_id)

            if user is None:
                msg = "User not found"
                raise UserNotFoundError(msg)

            # Revoke the old refresh token
            token_entity.is_revoked = True
            await uow.refresh_tokens.update(token_entity)

            access_token_delta = timedelta(seconds=self._access_token_expire_seconds)
            refresh_token_delta = timedelta(days=self._refresh_token_expire_days)

            access_token = self._token_service.create_access_token(
                user.id, access_token_delta
            )
            new_refresh_token = self._token_service.create_refresh_token(
                user.id, refresh_token_delta
            )

            expires_at = datetime.now(UTC) + refresh_token_delta
            new_refresh_token_entity = RefreshToken(
                user_id=user.id,
                token_hash=new_refresh_token,
                expires_at=expires_at,
            )
            await uow.refresh_tokens.add(new_refresh_token_entity)
            await uow.commit()

        return RefreshTokenOutput(
            access_token=access_token,
            refresh_token=new_refresh_token,
        )
