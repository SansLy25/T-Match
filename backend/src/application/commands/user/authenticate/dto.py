from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AuthenticateInput:
    email: str
    password: str


@dataclass(frozen=True)
class AuthenticateOutput:
    access_token: str
    refresh_token: str
    user_id: UUID
    first_name: str
    second_name: str
    email: str
    avatar_file_key: str | None
