from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ListMatchesInput:
    user_id: UUID


@dataclass(frozen=True)
class MatchUserOutput:
    match_id: UUID
    matched_user_id: UUID
    first_name: str
    second_name: str
    age: int
    city: str
    description: str | None
    photo_file_keys: list[str] | None
    created_at: datetime
