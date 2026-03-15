from typing import Protocol

from src.application.queries.interaction.list_incoming_likes.dto import (
    IncomingLikeOutput,
    ListIncomingLikesInput,
)


class ListIncomingLikesQueryHandlerInterface(Protocol):
    async def execute(self, dto: ListIncomingLikesInput) -> list[IncomingLikeOutput]:
        ...
