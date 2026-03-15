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
        if settings.FIREBASE_CREDENTIALS_PATH:
            return FirebasePushNotificationService(
                credentials_path=settings.FIREBASE_CREDENTIALS_PATH,
                android_channel_id=settings.FIREBASE_ANDROID_CHANNEL_ID,
            )
        return NoOpPushNotificationService()
