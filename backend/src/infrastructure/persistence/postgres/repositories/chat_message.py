from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.chat.entities.message import ChatMessage
from src.domain.chat.interfaces.message_repository import ChatMessageRepository
from src.infrastructure.persistence.postgres.mappers.chat_message import chat_message_entity_to_model


class SqlAlchemyChatMessageRepository(ChatMessageRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, message: ChatMessage) -> None:
        model = chat_message_entity_to_model(message)
        self._session.add(model)
        if message.id is None:
            message.id = model.id
