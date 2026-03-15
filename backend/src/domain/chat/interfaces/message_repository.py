from typing import Protocol

from src.domain.chat.entities.message import ChatMessage


class ChatMessageRepository(Protocol):
    async def add(self, message: ChatMessage) -> None: ...
