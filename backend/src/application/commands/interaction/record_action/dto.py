from dataclasses import dataclass
from uuid import UUID

from src.domain.interaction.enums import UserActionType


@dataclass(frozen=True)
class RecordUserActionInput:
    actor_user_id: UUID
    target_user_id: UUID
    action_type: UserActionType


@dataclass(frozen=True)
class RecordUserActionOutput:
    is_match: bool
    match_id: UUID | None
    matched_user_id: UUID | None
    chat_id: UUID | None
