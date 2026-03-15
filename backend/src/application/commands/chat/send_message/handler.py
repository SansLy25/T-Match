from src.application.commands.chat.send_message.dto import SendChatMessageInput, SendChatMessageOutput
from src.application.interfaces.uow import UnitOfWork
from src.domain.chat.entities.message import ChatMessage
from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError, ChatNotFoundError
from src.domain.user.value_objects.user_id import UserId


class SendChatMessageUsecase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, dto: SendChatMessageInput) -> SendChatMessageOutput:
        sender_user_id = UserId(dto.sender_user_id)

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
                cipher_text=dto.cipher_text,
            )
            await uow.chat_messages.add(message)
            await uow.commit()

        return SendChatMessageOutput(
            message_id=message.id,
            created_at=message.created_at,
        )
