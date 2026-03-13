from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.infrastructure.queries.user.get_profile import SqlAlchemyGetProfileQueryHandler


class QueryProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def get_profile_query_handler(
        self,
        session: AsyncSession,
    ) -> GetProfileQueryHandlerInterface:
        return SqlAlchemyGetProfileQueryHandler(session=session)
