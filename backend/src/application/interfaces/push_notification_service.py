from uuid import UUID

from typing import Protocol

from src.domain.user.entities.user import User


class PushNotificationService(Protocol):
    async def send_like_notification(
        self,
        *,
        recipient: User,
        liked_by_user: User,
        user_id: UUID,
    ) -> None: ...

    async def send_match_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
        user_id: UUID,
    ) -> None: ...

    async def send_message_received_notification(
        self,
        *,
        recipient: User,
        sender: User,
        chat_id: UUID,
        user_id: UUID,
        text: str,
    ) -> None: ...
