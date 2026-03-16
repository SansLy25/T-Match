from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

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
        android_push_token=None,
        hashed_password=HashedString(hashed_password),
    )


def mock_uow() -> MagicMock:
    uow = MagicMock(spec=UnitOfWork)
    uow.users = AsyncMock()
    uow.refresh_tokens = AsyncMock()
    uow.viewed_profiles = AsyncMock()
    uow.audit_events = AsyncMock()
    uow.user_actions = AsyncMock()
    uow.user_reports = AsyncMock()
    uow.matches = AsyncMock()
    uow.chats = AsyncMock()
    uow.chat_messages = AsyncMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.user_actions.get_by_users = AsyncMock(return_value=None)
    uow.user_actions.delete_by_users = AsyncMock()
    uow.user_reports.count_distinct_reporters_for_target_since = AsyncMock(return_value=0)
    uow.user_reports.get_distinct_reporters_count_by_targets_since = AsyncMock(return_value={})
    uow.matches.get_by_users = AsyncMock(return_value=None)
    uow.chats.get_by_users = AsyncMock(return_value=None)
    uow.chats.get_by_id = AsyncMock(return_value=None)

    async def save_message(message) -> None:
        if getattr(message, "id", None) is None:
            message.id = uuid4()

    async def save_entity(entity) -> None:
        if getattr(entity, "id", None) is None:
            entity.id = uuid4()

    uow.matches.add = AsyncMock(side_effect=save_entity)
    uow.chats.add = AsyncMock(side_effect=save_entity)
    uow.chat_messages.add = AsyncMock(side_effect=save_message)

    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=None)

    return uow
