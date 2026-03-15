from dataclasses import dataclass

from src.domain.user.value_objects.user_id import UserId


@dataclass(frozen=True)
class UpdateProfileInput:
    user_id: UserId
    description: str | None = None
    photo_file_keys: list[str] | None = None
    android_push_token: str | None = None
    update_android_push_token: bool = False


@dataclass(frozen=True)
class UpdateProfileOutput:
    user_id: str
    description: str | None
    photo_file_keys: list[str] | None
