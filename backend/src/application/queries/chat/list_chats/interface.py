from typing import Protocol

from src.application.queries.chat.list_chats.dto import ChatSummaryOutput, ListChatsInput


class ListChatsQueryHandlerInterface(Protocol):
    async def execute(self, dto: ListChatsInput) -> list[ChatSummaryOutput]:
        ...
