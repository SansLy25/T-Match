from typing import override

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from src.application.queries.interaction.list_incoming_likes.dto import (
    IncomingLikeOutput,
    ListIncomingLikesInput,
)
from src.application.queries.interaction.list_incoming_likes.interface import (
    ListIncomingLikesQueryHandlerInterface,
)
from src.domain.interaction.enums import UserActionType
from src.infrastructure.persistence.postgres.models.user import UserModel
from src.infrastructure.persistence.postgres.models.user_action import UserActionModel


class SqlAlchemyListIncomingLikesQueryHandler(ListIncomingLikesQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: ListIncomingLikesInput) -> list[IncomingLikeOutput]:
        actor_user = aliased(UserModel)
        current_user_action = aliased(UserActionModel)

        stmt = (
            select(UserActionModel, actor_user)
            .join(actor_user, actor_user.id == UserActionModel.actor_user_id)
            .outerjoin(
                current_user_action,
                and_(
                    current_user_action.actor_user_id == dto.user_id,
                    current_user_action.target_user_id == UserActionModel.actor_user_id,
                ),
            )
            .where(
                UserActionModel.target_user_id == dto.user_id,
                UserActionModel.action_type == UserActionType.LIKE,
                current_user_action.actor_user_id.is_(None),
            )
            .order_by(UserActionModel.created_at.desc())
        )
        result = await self._session.execute(stmt)
        return [
            IncomingLikeOutput(
                liked_by_user_id=user_model.id,
                liked_by_user_in_bank_id=user_model.in_bank_id,
                first_name=user_model.first_name,
                second_name=user_model.second_name,
                age=user_model.age,
                city=user_model.city,
                description=user_model.description,
                photo_file_keys=user_model.photo_file_keys,
                created_at=like_model.created_at,
            )
            for like_model, user_model in result.all()
        ]
