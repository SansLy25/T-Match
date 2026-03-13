from unittest.mock import AsyncMock, MagicMock
from uuid6 import uuid7

from src.application.interfaces.uow import UnitOfWork
from src.domain.user.entities.user import User
from src.domain.common.value_objects.hashed_string import HashedString
from src.domain.user.value_objects.user_id import UserId


def make_user(
    first_name: str = "Test",
    second_name: str = "User",
    email: str = "test@example.com",
    avatar_file_key: str | None = None,
    hashed_password: str = "hashed",
) -> User:
    return User(
        id=UserId(uuid7()),
        first_name=first_name,
        second_name=second_name,
        email=email,
        avatar_file_key=avatar_file_key,
        hashed_password=HashedString(hashed_password),
    )


def mock_uow() -> MagicMock:
    uow = MagicMock(spec=UnitOfWork)
    uow.users = AsyncMock()
    uow.refresh_tokens = AsyncMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=None)
    
    return uow
