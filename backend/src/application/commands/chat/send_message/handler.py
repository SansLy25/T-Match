from src.application.commands.chat.send_message.dto import SendChatMessageInput, SendChatMessageOutput
from src.application.interfaces.push_notification_service import PushNotificationService
from src.application.interfaces.uow import UnitOfWork
from src.domain.chat.entities.message import ChatMessage
from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError, ChatNotFoundError
from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId


class SendChatMessageUsecase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        push_notification_service: PushNotificationService,
    ) -> None:
        self._uow = uow
        self._push_notification_service = push_notification_service

    async def execute(self, dto: SendChatMessageInput) -> SendChatMessageOutput:
        sender_user_id = UserId(dto.sender_user_id)
        sender: User | None = None
        recipient: User | None = None

        async with self._uow as uow:
            chat = await uow.chats.get_by_id(dto.chat_id)
            if chat is None:
                raise ChatNotFoundError("Chat not found")
            if not chat.includes_participant(sender_user_id):
                raise ChatAccessDeniedError("User is not a participant of this chat")
            if chat.status != ChatStatus.OPEN:
                raise ChatClosedError("Messages cannot be sent to a blocked chat")

            message = ChatMessage(
                chat_id=dto.chat_id,
                sender_user_id=sender_user_id,
                text=dto.text,
            )
            await uow.chat_messages.add(message)
            sender = await uow.users.get_by_id(sender_user_id)
            recipient = await uow.users.get_by_id(chat.get_counterparty_id(sender_user_id))
            await uow.commit()

        if sender is None or recipient is None:
            raise ChatNotFoundError("Chat participant not found")

        await self._push_notification_service.send_message_received_notification(
            recipient=recipient,
            sender=sender,
            chat_id=dto.chat_id,
            text=dto.text,
        )

        return SendChatMessageOutput(
            message_id=message.id,
            created_at=message.created_at,
        )
