from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ListIncomingLikesInput:
    user_id: UUID


@dataclass(frozen=True)
class IncomingLikeOutput:
    liked_by_user_id: UUID
    liked_by_user_in_bank_id: str
    first_name: str
    second_name: str
    age: int
    city: str
    description: str | None
    photo_file_keys: list[str] | None
    created_at: datetime
