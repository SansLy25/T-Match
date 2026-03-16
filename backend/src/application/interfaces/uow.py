from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, Self

if TYPE_CHECKING:
    from src.domain.chat.interfaces.chat_repository import ChatRepository
    from src.domain.chat.interfaces.message_repository import ChatMessageRepository
    from src.domain.interaction.interfaces.audit_event_repository import AuditEventRepository
    from src.domain.interaction.interfaces.match_repository import MatchRepository
    from src.domain.interaction.interfaces.user_action_repository import UserActionRepository
    from src.domain.interaction.interfaces.user_report_repository import UserReportRepository
    from src.domain.recommendation.interfaces.viewed_profile_repository import ViewedProfileRepository
    from src.domain.user.repository.refresh_token import RefreshTokenRepository
    from src.domain.user.repository.user import UserRepository


class UnitOfWork(Protocol):
    users: UserRepository
    refresh_tokens: RefreshTokenRepository
    viewed_profiles: ViewedProfileRepository
    audit_events: AuditEventRepository
    user_actions: UserActionRepository
    user_reports: UserReportRepository
    matches: MatchRepository
    chats: ChatRepository
    chat_messages: ChatMessageRepository

    async def flush(self) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: object,
    ) -> None: ...
