from dishka import Provider, Scope, provide

from src.application.commands.chat.delete_chat.handler import DeleteChatUsecase
from src.application.commands.chat.send_message.handler import SendChatMessageUsecase
from src.application.interfaces.ml_service import MLService
from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.interaction.services import ReportSafetyService
from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class ChatUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def get_send_chat_message_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        report_safety: ReportSafetyService,
        ml_service: MLService,
        push_notification_service: PushNotificationService,
        settings: Settings,
    ) -> SendChatMessageUsecase:
        return SendChatMessageUsecase(
            uow=uow,
            report_safety=report_safety,
            ml_service=ml_service,
            push_notification_service=push_notification_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide
    def get_delete_chat_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        report_safety: ReportSafetyService,
        settings: Settings,
    ) -> DeleteChatUsecase:
        return DeleteChatUsecase(
            uow=uow,
            report_safety=report_safety,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )
