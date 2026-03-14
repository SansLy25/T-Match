from dataclasses import dataclass
from uuid import UUID

from src.domain.interaction.enums import UserActionType


@dataclass(frozen=True)
class RecordUserActionInput:
    actor_user_id: UUID
    target_user_id: UUID
    action_type: UserActionType
