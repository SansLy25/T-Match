from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.chat.enums import ChatStatus


class ChatCounterpartSchema(BaseModel):
    user_id: UUID = Field(description="Идентификатор собеседника.")
    first_name: str = Field(description="Имя собеседника.")
    second_name: str = Field(description="Фамилия собеседника.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Ключи фотографий собеседника в файловом хранилище.",
    )


class ChatMessageReadSchema(BaseModel):
    message_id: UUID = Field(description="Идентификатор сообщения.")
    sender_user_id: UUID = Field(description="Идентификатор пользователя, отправившего сообщение.")
    created_at: datetime = Field(description="Дата и время отправки сообщения.")
    text: str = Field(description="Текст сообщения.")


class ChatReadSchema(BaseModel):
    chat_id: UUID = Field(description="Идентификатор чата.")
    status: ChatStatus = Field(
        description="Статус чата: `OPEN` - чат открыт, `BLOCKED` - чат закрыт из-за блокировки."
    )
    counterpart: ChatCounterpartSchema = Field(description="Собеседник в чате.")
    messages: list[ChatMessageReadSchema] = Field(description="Сообщения чата в хронологическом порядке.")
    created_at: datetime = Field(description="Дата и время создания чата.")
    updated_at: datetime = Field(description="Дата и время последнего изменения чата.")


class ChatSummaryReadSchema(BaseModel):
    chat_id: UUID = Field(description="Идентификатор чата.")
    status: ChatStatus = Field(
        description="Статус чата: `OPEN` - чат открыт, `BLOCKED` - чат закрыт из-за блокировки."
    )
    counterpart: ChatCounterpartSchema = Field(description="Собеседник в чате.")
    created_at: datetime = Field(description="Дата и время создания чата.")
    updated_at: datetime = Field(description="Дата и время последнего изменения чата.")


class SendChatMessageSchema(BaseModel):
    text: str = Field(..., min_length=1, description="Текст отправляемого сообщения.")


class SentChatMessageSchema(BaseModel):
    message_id: UUID = Field(description="Идентификатор созданного сообщения.")
    created_at: datetime = Field(description="Дата и время создания сообщения.")
