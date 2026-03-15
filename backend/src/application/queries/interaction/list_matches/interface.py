from typing import Protocol

from src.application.queries.interaction.list_matches.dto import ListMatchesInput, MatchUserOutput


class ListMatchesQueryHandlerInterface(Protocol):
    async def execute(self, dto: ListMatchesInput) -> list[MatchUserOutput]:
        ...
