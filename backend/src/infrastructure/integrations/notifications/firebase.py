# pyright: reportMissingTypeStubs=false

import logging
from pathlib import Path
from uuid import UUID
from typing import override

import firebase_admin
from firebase_admin import credentials, messaging

from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.user.entities.user import User

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class FirebasePushNotificationService(PushNotificationService):
    def __init__(
        self,
        *,
        credentials_path: str,
    ) -> None:
        self._app = self._get_or_create_app(credentials_path)
        logger.info("Firebase push service initialized with credentials_path=%s", credentials_path)

    @override
    async def send_like_notification(
        self,
        *,
        recipient: User,
        liked_by_user: User,
        user_id: UUID,
    ) -> None:
        if not recipient.android_push_token:
            logger.info(
                "Skipping Firebase like notification: recipient_user_id=%s has no android_push_token",
                recipient.id.value,
            )
            return

        message = messaging.Message(
            token=recipient.android_push_token,
            notification=messaging.Notification(
                title="Новый лайк",
                body=f"Вы понравились {liked_by_user.first_name}",
            ),
            data={
                "type": "like_received",
                "user_id": str(user_id),
                "liked_by_user_id": str(liked_by_user.id.value),
                "liked_by_user_first_name": liked_by_user.first_name,
            },
            android=messaging.AndroidConfig(priority="high"),
        )
        try:
            message_id = messaging.send(message, app=self._app)
            logger.info(
                "Firebase like notification sent: message_id=%s recipient_user_id=%s liked_by_user_id=%s",
                message_id,
                recipient.id.value,
                liked_by_user.id.value,
            )
        except Exception:
            logger.exception("Failed to send Firebase like notification to user_id=%s", recipient.id.value)

    @override
    async def send_match_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
        user_id: UUID,
    ) -> None:
        if not recipient.android_push_token:
            logger.info(
                "Skipping Firebase match notification: recipient_user_id=%s has no android_push_token",
                recipient.id.value,
            )
            return

        message = messaging.Message(
            token=recipient.android_push_token,
            notification=messaging.Notification(
                title="У вас новое совпадение!",
                body=f"У вас мэтч с {matched_user.first_name}. Чат открыт.",
            ),
            data={
                "type": "match",
                "user_id": str(user_id),
                "chat_id": str(chat_id),
                "matched_user_id": str(matched_user.id.value),
                "matched_user_first_name": matched_user.first_name,
            },
            android=messaging.AndroidConfig(priority="high"),
        )
        try:
            message_id = messaging.send(message, app=self._app)
            logger.info(
                "Firebase match notification sent: message_id=%s recipient_user_id=%s matched_user_id=%s chat_id=%s",
                message_id,
                recipient.id.value,
                matched_user.id.value,
                chat_id,
            )
        except Exception:
            logger.exception("Failed to send Firebase match notification to user_id=%s", recipient.id.value)

    @override
    async def send_message_received_notification(
        self,
        *,
        recipient: User,
        sender: User,
        chat_id: UUID,
        user_id: UUID,
        text: str,
    ) -> None:
        if not recipient.android_push_token:
            logger.info(
                "Skipping Firebase message notification: recipient_user_id=%s has no android_push_token",
                recipient.id.value,
            )
            return

        preview = text if len(text) <= 120 else f"{text[:117]}..."
        message = messaging.Message(
            token=recipient.android_push_token,
            notification=messaging.Notification(
                title=f"Новое сообщение от {sender.first_name}",
                body=preview,
            ),
            data={
                "type": "message_received",
                "chat_id": str(chat_id),
                "user_id": str(user_id),
                "sender_user_id": str(sender.id.value),
                "sender_first_name": sender.first_name,
            },
            android=messaging.AndroidConfig(priority="high"),
        )
        try:
            message_id = messaging.send(message, app=self._app)
            logger.info(
                "Firebase message notification sent: message_id=%s recipient_user_id=%s sender_user_id=%s chat_id=%s",
                message_id,
                recipient.id.value,
                sender.id.value,
                chat_id,
            )
        except Exception:
            logger.exception("Failed to send Firebase message notification to user_id=%s", recipient.id.value)

    def _get_or_create_app(self, credentials_path: str) -> firebase_admin.App:
        app_name = "dating-backend"
        try:
            app = firebase_admin.get_app(app_name)
            logger.info("Reusing existing Firebase app: app_name=%s", app_name)
            return app
        except ValueError:
            certificate = credentials.Certificate(Path(credentials_path))
            app = firebase_admin.initialize_app(certificate, name=app_name)
            logger.info("Created Firebase app: app_name=%s", app_name)
            return app


class NoOpPushNotificationService(PushNotificationService):
    @override
    async def send_like_notification(
        self,
        *,
        recipient: User,
        liked_by_user: User,
        user_id: UUID,
    ) -> None:
        logger.info(
            "Skipping like notification because Firebase is disabled: recipient_user_id=%s liked_by_user_id=%s",
            recipient.id.value,
            liked_by_user.id.value,
        )
        _ = (recipient, liked_by_user, user_id)

    @override
    async def send_match_notification(
        self,
        *,
        recipient: User,
        matched_user: User,
        chat_id: UUID,
        user_id: UUID,
    ) -> None:
        logger.info(
            "Skipping match notification because Firebase is disabled: recipient_user_id=%s matched_user_id=%s chat_id=%s",
            recipient.id.value,
            matched_user.id.value,
            chat_id,
        )
        _ = (recipient, matched_user, chat_id, user_id)

    @override
    async def send_message_received_notification(
        self,
        *,
        recipient: User,
        sender: User,
        chat_id: UUID,
        user_id: UUID,
        text: str,
    ) -> None:
        logger.info(
            "Skipping message notification because Firebase is disabled: recipient_user_id=%s sender_user_id=%s chat_id=%s",
            recipient.id.value,
            sender.id.value,
            chat_id,
        )
        _ = (recipient, sender, chat_id, user_id, text)
