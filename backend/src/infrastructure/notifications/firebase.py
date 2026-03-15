import logging
from pathlib import Path
from uuid import UUID

import firebase_admin
from firebase_admin import credentials, messaging

from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.user.entities.user import User

logger = logging.getLogger(__name__)


class FirebasePushNotificationService(PushNotificationService):
    def __init__(
        self,
        *,
        credentials_path: str,
        android_channel_id: str,
    ) -> None:
        self._app = self._get_or_create_app(credentials_path)
        self._android_channel_id = android_channel_id

    async def send_chat_created_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
    ) -> None:
        if not recipient.android_push_token:
            return

        message = messaging.Message(
            token=recipient.android_push_token,
            notification=messaging.Notification(
                title="New chat created",
                body=f"You matched with {matched_user.first_name}",
            ),
            data={
                "type": "chat_created",
                "chat_id": str(chat_id),
                "matched_user_id": str(matched_user.id.value),
                "matched_user_first_name": matched_user.first_name,
            },
            android=messaging.AndroidConfig(
                priority="high",
                notification=messaging.AndroidNotification(
                    channel_id=self._android_channel_id,
                ),
            ),
        )
        try:
            messaging.send(message, app=self._app)
        except Exception:
            logger.exception("Failed to send Firebase chat notification to user_id=%s", recipient.id.value)

    def _get_or_create_app(self, credentials_path: str) -> firebase_admin.App:
        app_name = "dating-backend"
        try:
            return firebase_admin.get_app(app_name)
        except ValueError:
            certificate = credentials.Certificate(Path(credentials_path))
            return firebase_admin.initialize_app(certificate, name=app_name)


class NoOpPushNotificationService(PushNotificationService):
    async def send_chat_created_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
    ) -> None:
        _ = (recipient, matched_user, chat_id)
