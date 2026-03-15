from uuid import UUID

from sqlalchemy import Select, delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.user_action import UserActionModel


class SqlAlchemyUserActionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_users(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> UserAction | None:
        model = await self._session.scalar(
            select(UserActionModel).where(
                UserActionModel.actor_user_id == actor_user_id.value,
                UserActionModel.target_user_id == target_user_id.value,
            )
        )
        if model is None:
            return None
        return UserAction.create(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
            action_type=model.action_type,
        )

    async def upsert(self, action: UserAction) -> None:
        stmt = insert(UserActionModel).values(
            actor_user_id=action.actor_user_id.value,
            target_user_id=action.target_user_id.value,
            action_type=action.action_type,
            created_at=action.created_at,
            updated_at=action.updated_at,
        )
        stmt = stmt.on_conflict_do_update(
            constraint="uq_user_actions_actor_target",
            set_={
                "action_type": action.action_type,
                "updated_at": action.updated_at,
            },
        )
        await self._session.execute(stmt)

    async def delete_by_users(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> None:
        stmt = delete(UserActionModel).where(
            UserActionModel.actor_user_id == actor_user_id.value,
            UserActionModel.target_user_id == target_user_id.value,
        )
        await self._session.execute(stmt)

    async def get_target_ids_by_actor_and_actions(
        self,
        *,
        actor_user_id: UserId,
        action_types: set[UserActionType],
    ) -> set[UUID]:
        return await self._get_ids(
            select(UserActionModel.target_user_id).where(
                UserActionModel.actor_user_id == actor_user_id.value,
                UserActionModel.action_type.in_(action_types),
            )
        )

    async def get_actor_ids_by_target_and_actions(
        self,
        *,
        target_user_id: UserId,
        action_types: set[UserActionType],
    ) -> set[UUID]:
        return await self._get_ids(
            select(UserActionModel.actor_user_id).where(
                UserActionModel.target_user_id == target_user_id.value,
                UserActionModel.action_type.in_(action_types),
            )
        )

    async def _get_ids(self, stmt: Select[tuple[UUID]]) -> set[UUID]:
        result = await self._session.scalars(stmt)
        return set(result.all())
