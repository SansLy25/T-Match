from dishka import Provider, Scope, provide

from src.application.interfaces.push_notification_service import PushNotificationService
from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.notifications.firebase import (
    FirebasePushNotificationService,
    NoOpPushNotificationService,
)


class NotificationProvider(Provider):
    scope = Scope.APP

    @provide
    def get_push_notification_service(self, settings: Settings) -> PushNotificationService:
        if settings.firebase_credentials_path is not None:
            return FirebasePushNotificationService(
                credentials_path=str(settings.firebase_credentials_path),
            )
        return NoOpPushNotificationService()
