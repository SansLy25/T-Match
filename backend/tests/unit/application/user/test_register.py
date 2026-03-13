import pytest
from unittest.mock import MagicMock
from uuid6 import uuid7
from datetime import UTC
from dirty_equals import IsNow

from src.application.commands.user.register.dto import RegisterUserInput, RegisterUserOutput
from src.application.commands.user.register.handler import RegisterUserUsecase
from src.domain.common.value_objects.hashed_string import HashedString
from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId
from tests.unit.application.fixtures import mock_uow

pytestmark = pytest.mark.asyncio

class TestRegisterUserUsecase:
    async def test_success(self) -> None:
        uow = mock_uow()
        
        assigned_id = UserId(uuid7())
        def save_assign_id(user: User) -> None:
            user.id = assigned_id
            
        uow.users.add.side_effect = save_assign_id

        password_hasher = MagicMock()
        password_hasher.hash.return_value = HashedString("hashed")

        token_service = MagicMock()
        token_service.create_access_token.return_value = "access_token"
        token_service.create_refresh_token.return_value = "refresh_token"

        usecase = RegisterUserUsecase(
            uow=uow,
            password_hasher=password_hasher,
            token_service=token_service,
            access_token_expire_seconds=3600,
            refresh_token_expire_days=30,
        )
        
        dto = RegisterUserInput(
            first_name="First",
            second_name="Second",
            email="test@example.com",
            password="Password123!",
            avatar_file_key=None,
        )

        result = await usecase.execute(dto)

        assert isinstance(result, RegisterUserOutput)
        assert result.first_name == "First"
        assert result.email == "test@example.com"
        assert result.access_token == "access_token"
        assert result.refresh_token == "refresh_token"
        assert result.user_id == assigned_id.value
        password_hasher.hash.assert_called_once_with("Password123!")
        uow.users.add.assert_called_once()
        uow.commit.assert_called_once()
