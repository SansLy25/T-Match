from src.domain.interaction.entities.audit_event import AuditEvent
from src.domain.interaction.enums import AuditEventType
from src.domain.user.value_objects.user_id import UserId


class AuditEventService:
    def build_like_received_event(
        self,
        *,
        owner_user_id: UserId,
        actor_name: str,
    ) -> AuditEvent:
        return AuditEvent.create(
            owner_user_id=owner_user_id,
            event_type=AuditEventType.LIKE_RECEIVED,
            description=f"Пользователь {actor_name} лайкнул вас.",
        )

    def build_match_event(
        self,
        *,
        owner_user_id: UserId,
        other_user_name: str,
    ) -> AuditEvent:
        return AuditEvent.create(
            owner_user_id=owner_user_id,
            event_type=AuditEventType.MATCH,
            description=f"У вас произошёл мэтч с пользователем {other_user_name}. Чат открыт.",
        )

    def build_block_event(
        self,
        *,
        owner_user_id: UserId,
        target_name: str,
    ) -> AuditEvent:
        return AuditEvent.create(
            owner_user_id=owner_user_id,
            event_type=AuditEventType.BLOCK,
            description=f"Вы заблокировали пользователя {target_name}.",
        )

    def build_unblock_event(
        self,
        *,
        owner_user_id: UserId,
        target_name: str,
    ) -> AuditEvent:
        return AuditEvent.create(
            owner_user_id=owner_user_id,
            event_type=AuditEventType.UNBLOCK,
            description=f"Вы разблокировали пользователя {target_name}.",
        )

    def build_report_event(
        self,
        *,
        owner_user_id: UserId,
        target_name: str,
    ) -> AuditEvent:
        return AuditEvent.create(
            owner_user_id=owner_user_id,
            event_type=AuditEventType.REPORT,
            description=f"Вы пожаловались на пользователя {target_name}.",
        )
