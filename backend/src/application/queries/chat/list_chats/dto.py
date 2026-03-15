from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.chat.enums import ChatStatus


@dataclass(frozen=True)
class ListChatsInput:
    user_id: UUID


@dataclass(frozen=True)
class ChatSummaryOutput:
    chat_id: UUID
    status: ChatStatus
    counterpart_user_id: UUID
    counterpart_first_name: str
    counterpart_second_name: str
    counterpart_photo_file_keys: list[str] | None
    counterpart_public_key: str
    created_at: datetime
    updated_at: datetime
