from unittest.mock import AsyncMock, MagicMock

from uuid6 import uuid7

from src.application.interfaces.uow import UnitOfWork
from src.domain.common.value_objects.hashed_string import HashedString
from src.domain.user.entities.user import User
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId


def make_user(
    first_name: str = "Test",
    second_name: str = "User",
    gender: Gender = Gender.MALE,
    in_bank_id: str = "123456",
    email: str = "test@example.com",
    description: str | None = None,
    photo_file_keys: list[str] | None = None,
    hashed_password: str = "hashed",
) -> User:
    return User(
        id=UserId(uuid7()),
        city="Moscow",
        age=20,
        first_name=first_name,
        second_name=second_name,
        gender=gender,
        in_bank_id=in_bank_id,
        email=email,
        description=description,
        photo_file_keys=photo_file_keys,
        hashed_password=HashedString(hashed_password),
    )


def mock_uow() -> MagicMock:
    uow = MagicMock(spec=UnitOfWork)
    uow.users = AsyncMock()
    uow.refresh_tokens = AsyncMock()
    uow.viewed_profiles = AsyncMock()
    uow.user_actions = AsyncMock()
    uow.user_reports = AsyncMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.user_actions.get_by_users = AsyncMock(return_value=None)
    uow.user_reports.count_distinct_reporters_for_target_since = AsyncMock(return_value=0)
    uow.user_reports.get_distinct_reporters_count_by_targets_since = AsyncMock(return_value={})

    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=None)

    return uow
