from typing import override

from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from src.application.queries.interaction.list_matches.dto import ListMatchesInput, MatchUserOutput
from src.application.queries.interaction.list_matches.interface import ListMatchesQueryHandlerInterface
from src.infrastructure.persistence.postgres.models.match import MatchModel
from src.infrastructure.persistence.postgres.models.user import UserModel


class SqlAlchemyListMatchesQueryHandler(ListMatchesQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: ListMatchesInput) -> list[MatchUserOutput]:
        matched_user = aliased(UserModel)
        stmt = (
            select(MatchModel, matched_user)
            .join(
                matched_user,
                matched_user.id
                == case(
                    (MatchModel.first_user_id == dto.user_id, MatchModel.second_user_id),
                    else_=MatchModel.first_user_id,
                ),
            )
            .where(
                or_(
                    MatchModel.first_user_id == dto.user_id,
                    MatchModel.second_user_id == dto.user_id,
                )
            )
            .order_by(MatchModel.created_at.desc())
        )
        result = await self._session.execute(stmt)
        return [
            MatchUserOutput(
                match_id=match_model.id,
                matched_user_id=user_model.id,
                first_name=user_model.first_name,
                second_name=user_model.second_name,
                age=user_model.age,
                city=user_model.city,
                description=user_model.description,
                photo_file_keys=user_model.photo_file_keys,
                created_at=match_model.created_at,
            )
            for match_model, user_model in result.all()
        ]
