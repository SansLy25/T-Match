from typing import Protocol

from src.application.queries.chat.get_chat.dto import GetChatInput, GetChatOutput


class GetChatQueryHandlerInterface(Protocol):
    async def execute(self, dto: GetChatInput) -> GetChatOutput:
        ...
