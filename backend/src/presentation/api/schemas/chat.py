from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.chat.enums import ChatStatus


class ChatCounterpartSchema(BaseModel):
    user_id: UUID
    first_name: str
    second_name: str
    photo_file_keys: list[str] | None = None
    public_key: str


class ChatMessageReadSchema(BaseModel):
    message_id: UUID
    sender_user_id: UUID
    created_at: datetime
    cipher_text: str


class ChatReadSchema(BaseModel):
    chat_id: UUID
    status: ChatStatus
    counterpart: ChatCounterpartSchema
    messages: list[ChatMessageReadSchema]
    created_at: datetime
    updated_at: datetime


class ChatSummaryReadSchema(BaseModel):
    chat_id: UUID
    status: ChatStatus
    counterpart: ChatCounterpartSchema
    created_at: datetime
    updated_at: datetime


class SendChatMessageSchema(BaseModel):
    cipher_text: str = Field(..., min_length=1)


class SentChatMessageSchema(BaseModel):
    message_id: UUID
    created_at: datetime
