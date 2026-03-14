from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetFeedInput:
    user_id: UUID


@dataclass(frozen=True)
class RecommendedUserOutput:
    user_id: UUID
    in_bank_id: str
    first_name: str
    second_name: str
    age: int
    city: str
    description: str | None
    photo_file_keys: list[str] | None
    ready_to_give: bool


@dataclass(frozen=True)
class GetFeedOutput:
    candidates: list[RecommendedUserOutput]
