from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.chat.enums import ChatStatus


@dataclass(frozen=True)
class GetChatInput:
    chat_id: UUID
    user_id: UUID


@dataclass(frozen=True)
class ChatMessageOutput:
    message_id: UUID
    sender_user_id: UUID
    created_at: datetime
    cipher_text: str


@dataclass(frozen=True)
class GetChatOutput:
    chat_id: UUID
    status: ChatStatus
    counterpart_user_id: UUID
    counterpart_first_name: str
    counterpart_second_name: str
    counterpart_photo_file_keys: list[str] | None
    counterpart_public_key: str
    messages: list[ChatMessageOutput]
    created_at: datetime
    updated_at: datetime
