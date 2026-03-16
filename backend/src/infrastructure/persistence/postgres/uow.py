import re
from collections.abc import Mapping
from typing import Any, Self, cast, override

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.application.interfaces.uow import UnitOfWork
from src.domain.common.exceptions import AlreadyExistsError
from src.domain.user.exceptions import (
    RefreshTokenAlreadyExistsError,
    UserEmailAlreadyExistsError,
    UserNameAlreadyExistsError,
)
from src.infrastructure.persistence.postgres.repositories.chat import SqlAlchemyChatRepository
from src.infrastructure.persistence.postgres.repositories.chat_message import SqlAlchemyChatMessageRepository
from src.infrastructure.persistence.postgres.repositories.audit_event import SqlAlchemyAuditEventRepository
from src.infrastructure.persistence.postgres.repositories.refresh_token import SqlAlchemyRefreshTokenRepository
from src.infrastructure.persistence.postgres.repositories.match import SqlAlchemyMatchRepository
from src.infrastructure.persistence.postgres.repositories.user import SqlAlchemyUserRepository
from src.infrastructure.persistence.postgres.repositories.user_action import SqlAlchemyUserActionRepository
from src.infrastructure.persistence.postgres.repositories.user_report import SqlAlchemyUserReportRepository
from src.infrastructure.persistence.postgres.repositories.viewed_profile import SqlAlchemyViewedProfileRepository

_CONSTRAINT_MAP: dict[str, tuple[type[AlreadyExistsError], str]] = {
    "uq_users_email": (UserEmailAlreadyExistsError, "email"),
    "uq_users_username": (UserNameAlreadyExistsError, "username"),
    "uq_refresh_tokens_token_hash": (RefreshTokenAlreadyExistsError, "token_hash"),
}


def _extract_param(exc: IntegrityError, param_key: str) -> str:
    if isinstance(exc.params, dict):
        params: Mapping[str, Any] = cast("Mapping[str, Any]", exc.params)
        return str(params.get(param_key, "unknown"))

    detail = str(exc.orig) if exc.orig else str(exc)
    match = re.search(rf"\({param_key}\)=\(([^)]+)\)", detail)
    if match:
        return match.group(1)

    return "unknown"


def _raise_for_integrity(exc: IntegrityError) -> None:
    detail = str(exc.orig) if exc.orig else str(exc)
    for constraint_name, (error_cls, param_key) in _CONSTRAINT_MAP.items():
        if constraint_name in detail:
            value = _extract_param(exc, param_key)
            msg = f"Already exists: {value}"
            raise error_cls(msg, value=value) from exc
    raise exc


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory: async_sessionmaker[AsyncSession] = session_factory
        self._session: AsyncSession | None = None

    @property
    def session(self) -> AsyncSession:
        if self._session is None:
            msg = "UnitOfWork is not entered. Use 'async with uow:' first."
            raise RuntimeError(msg)
        return self._session

    @override
    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        self.users = SqlAlchemyUserRepository(self._session)
        self.refresh_tokens = SqlAlchemyRefreshTokenRepository(self._session)
        self.viewed_profiles = SqlAlchemyViewedProfileRepository(self._session)
        self.audit_events = SqlAlchemyAuditEventRepository(self._session)
        self.user_actions = SqlAlchemyUserActionRepository(self._session)
        self.user_reports = SqlAlchemyUserReportRepository(self._session)
        self.matches = SqlAlchemyMatchRepository(self._session)
        self.chats = SqlAlchemyChatRepository(self._session)
        self.chat_messages = SqlAlchemyChatMessageRepository(self._session)
        return self

    @override
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: object,
    ) -> None:
        if self._session:
            if exc_val is not None:
                await self._session.rollback()
            await self._session.close()

    @override
    async def flush(self) -> None:
        if not self._session:
            return
        try:
            await self._session.flush()
        except IntegrityError as exc:
            await self._session.rollback()
            _raise_for_integrity(exc)

    @override
    async def commit(self) -> None:
        if not self._session:
            return
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            _raise_for_integrity(exc)

    @override
    async def rollback(self) -> None:
        if self._session:
            await self._session.rollback()
