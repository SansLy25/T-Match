from typing import override

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.interaction.entities.match import Match
from src.domain.interaction.interfaces.match_repository import MatchRepository
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.mappers.match import (
    match_entity_to_model,
    match_model_to_entity,
)
from src.infrastructure.persistence.postgres.models.match import MatchModel


class SqlAlchemyMatchRepository(MatchRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, match: Match) -> None:
        model = match_entity_to_model(match)
        self._session.add(model)
        if match.id is None:
            match.id = model.id

    @override
    async def get_by_users(
        self,
        *,
        first_user_id: UserId,
        second_user_id: UserId,
    ) -> Match | None:
        ordered_match = Match.create(
            first_user_id=first_user_id,
            second_user_id=second_user_id,
        )
        stmt = select(MatchModel).where(
            MatchModel.first_user_id == ordered_match.first_user_id.value,
            MatchModel.second_user_id == ordered_match.second_user_id.value,
        )
        result = await self._session.scalar(stmt)
        return match_model_to_entity(result) if result else None
