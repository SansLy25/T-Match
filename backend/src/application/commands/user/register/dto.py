from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RegisterUserInput:
    first_name: str
    second_name: str
    email: str
    password: str
    avatar_file_key: str | None = None


@dataclass(frozen=True)
class RegisterUserOutput:
    access_token: str
    refresh_token: str
    user_id: UUID
    first_name: str
    second_name: str
    email: str
    avatar_file_key: str | None
