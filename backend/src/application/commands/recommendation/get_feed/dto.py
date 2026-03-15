from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetFeedInput:
    user_id: UUID


@dataclass(frozen=True)
class RecommendedUserOutput:
    user_id: UUID
    first_name: str
    second_name: str
    age: int
    city: str
    description: str | None
    photo_file_keys: list[str] | None
    tags: list[str]
    explanation: list[str]


@dataclass(frozen=True)
class GetFeedOutput:
    candidates: list[RecommendedUserOutput]
    ml_used: bool
