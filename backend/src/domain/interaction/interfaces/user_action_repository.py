from typing import Protocol
from uuid import UUID

from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.user.value_objects.user_id import UserId


class UserActionRepository(Protocol):
    async def upsert(self, action: UserAction) -> None: ...

    async def delete_by_users(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> None: ...

    async def get_by_users(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> UserAction | None: ...

    async def get_target_ids_by_actor_and_actions(
        self,
        *,
        actor_user_id: UserId,
        action_types: set[UserActionType],
    ) -> set[UUID]: ...

    async def get_actor_ids_by_target_and_actions(
        self,
        *,
        target_user_id: UserId,
        action_types: set[UserActionType],
    ) -> set[UUID]: ...
