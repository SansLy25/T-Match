from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.common.base import BaseEntity
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.exceptions import InvalidInteractionError

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class UserAction(BaseEntity):
    actor_user_id: "UserId"
    target_user_id: "UserId"
    action_type: UserActionType

    def __post_init__(self) -> None:
        if self.actor_user_id == self.target_user_id:
            msg = "User cannot interact with themselves"
            raise InvalidInteractionError(msg)

    @classmethod
    def create(
        cls,
        *,
        actor_user_id: "UserId",
        target_user_id: "UserId",
        action_type: UserActionType,
    ) -> "UserAction":
        return cls(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
            action_type=action_type,
        )
