from uuid import UUID

from typing import Protocol

from src.domain.user.entities.user import User


class PushNotificationService(Protocol):
    async def send_chat_created_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
    ) -> None: ...
