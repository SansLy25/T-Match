from dataclasses import dataclass
from uuid import UUID

from src.domain.user.value_objects.user_id import UserId


@dataclass(frozen=True)
class GetProfileInput:
    user_id: UserId


@dataclass(frozen=True)
class GetProfileOutput:
    user_id: UUID
    first_name: str
    second_name: str
    email: str
    avatar_file_key: str | None
