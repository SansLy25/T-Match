from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class SendChatMessageInput:
    chat_id: UUID
    sender_user_id: UUID
    cipher_text: str


@dataclass(frozen=True)
class SendChatMessageOutput:
    message_id: UUID
    created_at: datetime
