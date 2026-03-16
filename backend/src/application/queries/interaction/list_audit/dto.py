from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.interaction.enums import AuditEventType


@dataclass(frozen=True)
class ListAuditEventsInput:
    user_id: UUID


@dataclass(frozen=True)
class AuditEventOutput:
    event_type: AuditEventType
    title: str
    description: str
    created_at: datetime
