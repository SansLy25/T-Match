import logging

from dishka import Provider, Scope, provide

from src.application.interfaces.push_notification_service import PushNotificationService
from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.notifications.firebase import (
    FirebasePushNotificationService,
    NoOpPushNotificationService,
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class NotificationProvider(Provider):
    scope = Scope.APP

    @provide
    def get_push_notification_service(self, settings: Settings) -> PushNotificationService:
        if settings.firebase_credentials_path is not None:
            logger.info(
                "Firebase notifications enabled with credentials_path=%s",
                settings.firebase_credentials_path,
            )
            return FirebasePushNotificationService(
                credentials_path=str(settings.firebase_credentials_path),
            )
        logger.info("Firebase notifications disabled: credentials file was not found")
        return NoOpPushNotificationService()
