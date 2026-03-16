from typing import Protocol

from src.domain.interaction.entities.audit_event import AuditEvent


class AuditEventRepository(Protocol):
    async def add(self, event: AuditEvent) -> None: ...
