from typing import Protocol

from src.application.queries.interaction.list_audit.dto import AuditEventOutput, ListAuditEventsInput


class ListAuditEventsQueryHandlerInterface(Protocol):
    async def execute(self, dto: ListAuditEventsInput) -> list[AuditEventOutput]: ...
