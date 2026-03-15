from typing import Protocol

from src.domain.interaction.entities.match import Match
from src.domain.user.value_objects.user_id import UserId


class MatchRepository(Protocol):
    async def add(self, match: Match) -> None: ...

    async def get_by_users(
        self,
        *,
        first_user_id: UserId,
        second_user_id: UserId,
    ) -> Match | None: ...
