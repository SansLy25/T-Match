from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class LikeUserInput:
    actor_user_id: UUID
    target_user_id: UUID


@dataclass(frozen=True)
class LikeUserOutput:
    is_match: bool
    match_id: UUID | None
    matched_user_id: UUID | None
    chat_id: UUID | None
