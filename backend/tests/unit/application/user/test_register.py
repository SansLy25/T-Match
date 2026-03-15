from unittest.mock import AsyncMock, MagicMock

import pytest
from uuid6 import uuid7

from src.application.commands.user.register.dto import RegisterUserInput, RegisterUserOutput
from src.application.commands.user.register.handler import RegisterUserUsecase
from src.domain.common.value_objects.hashed_string import HashedString
from src.domain.user.entities.user import User
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId
from tests.unit.application.fixtures import mock_uow

pytestmark = pytest.mark.asyncio

class TestRegisterUserUsecase:
    async def test_success(self) -> None:
        uow = mock_uow()

        assigned_id = UserId(uuid7())
        saved_user: User | None = None

        def save_assign_id(user: User) -> None:
            nonlocal saved_user
            saved_user = user
            user.id = assigned_id

        uow.users.add.side_effect = save_assign_id

        password_hasher = MagicMock()
        password_hasher.hash.return_value = HashedString("hashed")

        token_service = MagicMock()
        token_service.create_access_token.return_value = "access_token"
        token_service.create_refresh_token.return_value = "refresh_token"

        transaction_provider = AsyncMock()
        transaction_provider.get_transactions_for_bank_id.return_value = []

        ml_service = AsyncMock()

        usecase = RegisterUserUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
            transaction_provider=transaction_provider,
            ml_service=ml_service,
        )

        dto = RegisterUserInput(
            first_name="First",
            city="Moscow",
            age=40,
            second_name="Second",
            gender=Gender.MALE,
            in_bank_id="123456",
            email="test@example.com",
            public_key="public-key",
            password="Password123!",
            description=None,
            photo_file_keys=None,
        )

        result = await usecase.execute(dto)

        assert isinstance(result, RegisterUserOutput)
        assert result.first_name == "First"
        assert saved_user.gender == Gender.MALE
        assert saved_user.in_bank_id == "123456"
        assert saved_user.email == "test@example.com"
        assert saved_user.public_key == "public-key"
        assert saved_user.description is None
        assert saved_user.photo_file_keys is None
        assert saved_user.hashed_password == HashedString("hashed")
        assert result.access_token == "access_token"
        assert result.refresh_token == "refresh_token"
        assert result.user_id == assigned_id.value
        assert result.public_key == "public-key"
        password_hasher.hash.assert_called_once_with("Password123!")
        uow.users.add.assert_called_once()
        uow.commit.assert_called_once()
        ml_service.register_user.assert_called_once()
