from typing import Protocol
from uuid import UUID

from src.domain.chat.entities.chat import Chat
from src.domain.user.value_objects.user_id import UserId


class ChatRepository(Protocol):
    async def add(self, chat: Chat) -> None: ...

    async def get_by_id(self, chat_id: UUID) -> Chat | None: ...

    async def get_by_users(self, *, first_user_id: UserId, second_user_id: UserId) -> Chat | None: ...

    async def update(self, chat: Chat) -> None: ...

    async def delete(self, chat_id: UUID) -> None: ...
