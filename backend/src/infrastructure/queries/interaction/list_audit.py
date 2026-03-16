from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.interaction.list_audit.dto import AuditEventOutput, ListAuditEventsInput
from src.application.queries.interaction.list_audit.interface import (
    ListAuditEventsQueryHandlerInterface,
)
from src.domain.interaction.enums import AuditEventType
from src.infrastructure.persistence.postgres.models.audit_event import AuditEventModel

_AUDIT_TITLES: dict[AuditEventType, str] = {
    AuditEventType.LIKE_RECEIVED: "Вас лайкнули",
    AuditEventType.MATCH: "Произошел мэтч",
    AuditEventType.BLOCK: "Блок пользователя",
    AuditEventType.UNBLOCK: "Разблок пользователя",
    AuditEventType.REPORT: "Жалоба",
}


class SqlAlchemyListAuditEventsQueryHandler(ListAuditEventsQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: ListAuditEventsInput) -> list[AuditEventOutput]:
        stmt = (
            select(AuditEventModel)
            .where(AuditEventModel.owner_user_id == dto.user_id)
            .order_by(AuditEventModel.created_at.desc())
        )
        result = await self._session.scalars(stmt)
        return [
            AuditEventOutput(
                event_type=model.event_type,
                title=_AUDIT_TITLES[model.event_type],
                description=model.description,
                created_at=model.created_at,
            )
            for model in result.all()
        ]
