from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from src.domain.common.base import BaseEntity
from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class RefreshToken(BaseEntity):
    id: UUID | None = field(default=None)
    user_id: UserId
    token_hash: str
    expires_at: datetime
    is_revoked: bool = field(default=False)
