from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class DeleteChatInput:
    chat_id: UUID
    user_id: UUID
