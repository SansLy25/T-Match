from src.domain.interaction.entities.audit_event import AuditEvent
from src.infrastructure.persistence.postgres.models.audit_event import AuditEventModel


class SqlAlchemyAuditEventRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def add(self, event: AuditEvent) -> None:
        self._session.add(
            AuditEventModel(
                owner_user_id=event.owner_user_id.value,
                event_type=event.event_type,
                description=event.description,
                created_at=event.created_at,
                updated_at=event.updated_at,
            )
        )
