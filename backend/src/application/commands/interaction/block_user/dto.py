from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class BlockUserInput:
    actor_user_id: UUID
    target_user_id: UUID
