from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.chat.get_chat.interface import GetChatQueryHandlerInterface
from src.application.queries.chat.list_chats.interface import ListChatsQueryHandlerInterface
from src.application.queries.interaction.list_audit.interface import ListAuditEventsQueryHandlerInterface
from src.application.queries.interaction.list_incoming_likes.interface import (
    ListIncomingLikesQueryHandlerInterface,
)
from src.application.queries.interaction.list_matches.interface import ListMatchesQueryHandlerInterface
from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.infrastructure.queries.chat.get_chat import SqlAlchemyGetChatQueryHandler
from src.infrastructure.queries.chat.list_chats import SqlAlchemyListChatsQueryHandler
from src.infrastructure.queries.interaction.list_audit import SqlAlchemyListAuditEventsQueryHandler
from src.infrastructure.queries.interaction.list_incoming_likes import (
    SqlAlchemyListIncomingLikesQueryHandler,
)
from src.infrastructure.queries.interaction.list_matches import SqlAlchemyListMatchesQueryHandler
from src.infrastructure.queries.user.get_profile import SqlAlchemyGetProfileQueryHandler


class QueryProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def get_profile_query_handler(
        self,
        session: AsyncSession,
    ) -> GetProfileQueryHandlerInterface:
        return SqlAlchemyGetProfileQueryHandler(session=session)

    @provide
    def get_list_matches_query_handler(
        self,
        session: AsyncSession,
    ) -> ListMatchesQueryHandlerInterface:
        return SqlAlchemyListMatchesQueryHandler(session=session)

    @provide
    def get_list_audit_events_query_handler(
        self,
        session: AsyncSession,
    ) -> ListAuditEventsQueryHandlerInterface:
        return SqlAlchemyListAuditEventsQueryHandler(session=session)

    @provide
    def get_list_incoming_likes_query_handler(
        self,
        session: AsyncSession,
    ) -> ListIncomingLikesQueryHandlerInterface:
        return SqlAlchemyListIncomingLikesQueryHandler(session=session)

    @provide
    def get_list_chats_query_handler(
        self,
        session: AsyncSession,
    ) -> ListChatsQueryHandlerInterface:
        return SqlAlchemyListChatsQueryHandler(session=session)

    @provide
    def get_chat_query_handler(
        self,
        session: AsyncSession,
    ) -> GetChatQueryHandlerInterface:
        return SqlAlchemyGetChatQueryHandler(session=session)
