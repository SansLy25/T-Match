from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.common.base import BaseEntity
from src.domain.interaction.enums import AuditEventType

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class AuditEvent(BaseEntity):
    owner_user_id: "UserId"
    event_type: AuditEventType
    description: str

    @classmethod
    def create(
        cls,
        *,
        owner_user_id: "UserId",
        event_type: AuditEventType,
        description: str,
    ) -> "AuditEvent":
        return cls(
            owner_user_id=owner_user_id,
            event_type=event_type,
            description=description,
        )
