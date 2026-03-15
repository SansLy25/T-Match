from dataclasses import dataclass
from uuid import UUID

from src.domain.user.value_objects.user_id import UserId


@dataclass(frozen=True)
class GetProfileInput:
    user_id: UserId


@dataclass(frozen=True)
class GetProfileOutput:
    user_id: UUID
    age: int
    city: str
    first_name: str
    second_name: str
    email: str
    public_key: str
    description: str | None
    photo_file_keys: list[str] | None
    ready_to_give: bool
