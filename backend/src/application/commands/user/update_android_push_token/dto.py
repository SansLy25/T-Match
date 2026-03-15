from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class UpdateAndroidPushTokenInput:
    user_id: UUID
    android_push_token: str | None
