from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.user.entities.refresh_token import RefreshToken
from src.domain.user.repository.refresh_token import RefreshTokenRepository
from src.infrastructure.persistence.postgres.mappers.refresh_token import (
    refresh_token_entity_to_model,
    refresh_token_model_to_entity,
)
from src.infrastructure.persistence.postgres.models.refresh_token import RefreshTokenModel


class SqlAlchemyRefreshTokenRepository(RefreshTokenRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, token: RefreshToken) -> None:
        model = refresh_token_entity_to_model(token)
        self._session.add(model)
        await self._session.flush()

        if token.id is None:
            token.id = model.id

    async def get_by_token_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
        result = await self._session.scalar(stmt)
        return refresh_token_model_to_entity(result) if result else None

    async def update(self, token: RefreshToken) -> None:
        model = refresh_token_entity_to_model(token)
        await self._session.merge(model)
