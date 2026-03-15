from dataclasses import dataclass
from uuid import UUID

from src.domain.user.enums import Gender


@dataclass(frozen=True)
class RegisterUserInput:
    first_name: str
    second_name: str
    gender: Gender
    in_bank_id: str
    city: str
    age: int
    email: str
    public_key: str
    password: str
    description: str | None = None
    photo_file_keys: list[str] | None = None


@dataclass(frozen=True)
class RegisterUserOutput:
    access_token: str
    refresh_token: str
    user_id: UUID
    first_name: str
    second_name: str
    email: str
    public_key: str
    description: str | None
    photo_file_keys: list[str] | None
