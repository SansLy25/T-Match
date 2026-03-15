from typing import override

from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from src.application.queries.chat.list_chats.dto import ChatSummaryOutput, ListChatsInput
from src.application.queries.chat.list_chats.interface import ListChatsQueryHandlerInterface
from src.infrastructure.persistence.postgres.models.chat import ChatModel
from src.infrastructure.persistence.postgres.models.user import UserModel


class SqlAlchemyListChatsQueryHandler(ListChatsQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: ListChatsInput) -> list[ChatSummaryOutput]:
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
            .where(or_(ChatModel.first_user_id == dto.user_id, ChatModel.second_user_id == dto.user_id))
            .order_by(ChatModel.updated_at.desc())
        )
        result = await self._session.execute(stmt)
        return [
            ChatSummaryOutput(
                chat_id=chat_model.id,
                status=chat_model.status,
                counterpart_user_id=counterpart_user.id,
                counterpart_first_name=counterpart_user.first_name,
                counterpart_second_name=counterpart_user.second_name,
                counterpart_photo_file_keys=counterpart_user.photo_file_keys,
                counterpart_public_key=counterpart_user.public_key,
                created_at=chat_model.created_at,
                updated_at=chat_model.updated_at,
            )
            for chat_model, counterpart_user in result.all()
        ]
