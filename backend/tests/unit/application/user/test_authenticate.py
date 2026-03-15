from unittest.mock import MagicMock

import pytest

from src.application.commands.user.authenticate.dto import AuthenticateInput, AuthenticateOutput
from src.application.commands.user.authenticate.handler import AuthenticateUsecase
from src.domain.user.exceptions import InvalidCredentialsError, UserNotFoundError
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio

class TestAuthenticateUsecase:
    async def test_success(self) -> None:
        user = make_user()
        user_id = user.id

        uow = mock_uow()
        uow.users.get_by_email.return_value = user

        password_hasher = MagicMock()
        password_hasher.verify.return_value = True

        token_service = MagicMock()
        token_service.create_access_token.return_value = "access_token"
        token_service.create_refresh_token.return_value = "refresh_token"

        usecase = AuthenticateUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
        )
        dto = AuthenticateInput(email=user.email, password="password")

        result = await usecase.execute(dto)

        assert isinstance(result, AuthenticateOutput)
        assert result.user_id == user_id.value
        assert result.email == user.email
        assert result.access_token == "access_token"
        assert result.refresh_token == "refresh_token"
        uow.users.get_by_email.assert_called_once_with(user.email)
        password_hasher.verify.assert_called_once_with("password", user.hashed_password)
        uow.users.update.assert_not_called()

    async def test_success_updates_android_push_token_when_passed(self) -> None:
        user = make_user()

        uow = mock_uow()
        uow.users.get_by_email.return_value = user

        password_hasher = MagicMock()
        password_hasher.verify.return_value = True

        token_service = MagicMock()
        token_service.create_access_token.return_value = "access_token"
        token_service.create_refresh_token.return_value = "refresh_token"

        usecase = AuthenticateUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
        )
        dto = AuthenticateInput(
            email=user.email,
            password="password",
            android_push_token="fcm-token",
        )

        await usecase.execute(dto)

        assert user.android_push_token == "fcm-token"
        uow.users.update.assert_called_once_with(user)

    async def test_user_not_found(self) -> None:
        uow = mock_uow()
        uow.users.get_by_email.return_value = None

        usecase = AuthenticateUsecase(
            uow=uow,
            password_hasher=MagicMock(),
            token_service=MagicMock(),
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
        )
        dto = AuthenticateInput(email="nobody@example.com", password="password")

        with pytest.raises(UserNotFoundError):
            await usecase.execute(dto)

    async def test_invalid_password(self) -> None:
        user = make_user()

        uow = mock_uow()
        uow.users.get_by_email.return_value = user

        password_hasher = MagicMock()
        password_hasher.verify.return_value = False

        usecase = AuthenticateUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=MagicMock(),
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
        )
        dto = AuthenticateInput(email=user.email, password="wrong")

        with pytest.raises(InvalidCredentialsError):
            await usecase.execute(dto)
