from dishka import Provider, Scope, provide

from src.application.commands.chat.delete_chat.handler import DeleteChatUsecase
from src.application.commands.chat.send_message.handler import SendChatMessageUsecase
from src.application.interfaces.push_notification_service import PushNotificationService
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class ChatUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def get_send_chat_message_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        push_notification_service: PushNotificationService,
    ) -> SendChatMessageUsecase:
        return SendChatMessageUsecase(
            uow=uow,
            push_notification_service=push_notification_service,
        )

    @provide
    def get_delete_chat_usecase(self, uow: SqlAlchemyUnitOfWork) -> DeleteChatUsecase:
        return DeleteChatUsecase(uow=uow)
