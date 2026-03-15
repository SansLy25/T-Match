from typing import override
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.chat.entities.chat import Chat
from src.domain.chat.interfaces.chat_repository import ChatRepository
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.mappers.chat import (
    chat_entity_to_model,
    chat_model_to_entity,
)
from src.infrastructure.persistence.postgres.models.chat import ChatModel


class SqlAlchemyChatRepository(ChatRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, chat: Chat) -> None:
        model = chat_entity_to_model(chat)
        self._session.add(model)
        if chat.id is None:
            chat.id = model.id

    @override
    async def get_by_id(self, chat_id: UUID) -> Chat | None:
        result = await self._session.scalar(select(ChatModel).where(ChatModel.id == chat_id))
        return chat_model_to_entity(result) if result else None

    @override
    async def get_by_users(self, *, first_user_id: UserId, second_user_id: UserId) -> Chat | None:
        ordered_chat = Chat.create(
            first_user_id=first_user_id,
            second_user_id=second_user_id,
        )
        stmt = select(ChatModel).where(
            ChatModel.first_user_id == ordered_chat.first_user_id.value,
            ChatModel.second_user_id == ordered_chat.second_user_id.value,
        )
        result = await self._session.scalar(stmt)
        return chat_model_to_entity(result) if result else None

    @override
    async def update(self, chat: Chat) -> None:
        await self._session.merge(chat_entity_to_model(chat))

    @override
    async def delete(self, chat_id: UUID) -> None:
        model = await self._session.scalar(select(ChatModel).where(ChatModel.id == chat_id))
        if model is not None:
            await self._session.delete(model)
