from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from uuid import UUID

from src.domain.common.base import BaseEntity

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class ChatMessage(BaseEntity):
    id: UUID | None = field(default=None)
    chat_id: UUID
    sender_user_id: "UserId"
    cipher_text: str

    def __post_init__(self) -> None:
        if not self.cipher_text.strip():
            msg = "Message cipher text cannot be empty"
            raise ValueError(msg)
