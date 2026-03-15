from typing import override

from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from src.application.queries.chat.get_chat.dto import ChatMessageOutput, GetChatInput, GetChatOutput
from src.application.queries.chat.get_chat.interface import GetChatQueryHandlerInterface
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatNotFoundError
from src.infrastructure.persistence.postgres.models.chat import ChatModel
from src.infrastructure.persistence.postgres.models.chat_message import ChatMessageModel
from src.infrastructure.persistence.postgres.models.user import UserModel


class SqlAlchemyGetChatQueryHandler(GetChatQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: GetChatInput) -> GetChatOutput:
        counterpart = aliased(UserModel)
        stmt = (
            select(ChatModel, counterpart)
            .join(
                counterpart,
                counterpart.id
                == case(
                    (ChatModel.first_user_id == dto.user_id, ChatModel.second_user_id),
                    else_=ChatModel.first_user_id,
                ),
            )
            .where(ChatModel.id == dto.chat_id)
            .where(or_(ChatModel.first_user_id == dto.user_id, ChatModel.second_user_id == dto.user_id))
        )
        result = await self._session.execute(stmt)
        row = result.first()
        if row is None:
            chat_exists = await self._session.scalar(select(ChatModel.id).where(ChatModel.id == dto.chat_id))
            if chat_exists is None:
                raise ChatNotFoundError("Chat not found")
            raise ChatAccessDeniedError("User is not a participant of this chat")

        chat_model, counterpart_user = row
        messages_result = await self._session.execute(
            select(ChatMessageModel)
            .where(ChatMessageModel.chat_id == dto.chat_id)
            .order_by(ChatMessageModel.created_at.asc(), ChatMessageModel.id.asc())
        )
        messages = [
            ChatMessageOutput(
                message_id=message.id,
                sender_user_id=message.sender_user_id,
                created_at=message.created_at,
                cipher_text=message.cipher_text,
            )
            for message in messages_result.scalars().all()
        ]

        return GetChatOutput(
            chat_id=chat_model.id,
            status=chat_model.status,
            counterpart_user_id=counterpart_user.id,
            counterpart_first_name=counterpart_user.first_name,
            counterpart_second_name=counterpart_user.second_name,
            counterpart_photo_file_keys=counterpart_user.photo_file_keys,
            counterpart_public_key=counterpart_user.public_key,
            messages=messages,
            created_at=chat_model.created_at,
            updated_at=chat_model.updated_at,
        )
