from dataclasses import dataclass
from uuid import UUID

from pydantic import EmailStr


@dataclass(frozen=True)
class AuthenticateInput:
    email: str
    password: str
    android_push_token: str | None = None


@dataclass(frozen=True)
class AuthenticateOutput:
    access_token: str
    refresh_token: str
    user_id: UUID
    first_name: str
    second_name: str
    email: EmailStr
    description: str | None = None
    photo_file_keys: list[str] | None = None
