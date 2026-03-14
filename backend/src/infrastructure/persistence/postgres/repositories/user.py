from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.mappers.user import (
    user_entity_to_model,
    user_model_to_entity,
)
from src.infrastructure.persistence.postgres.models.user import UserModel


class SqlAlchemyUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    async def add(self, user: User) -> None:
        model = user_entity_to_model(user)
        self._session.add(model)
        # The user.id is never None (UserId)

    async def add_many(self, users: list[User]) -> None:
        self._session.add_all([user_entity_to_model(user) for user in users])

    async def get_by_id(self, user_id: UserId) -> User | None:
        result = await self._session.scalar(
            select(UserModel).where(UserModel.id == user_id.value)
        )
        return user_model_to_entity(result) if result else None

    async def get_by_ids(self, user_ids: list[UUID]) -> list[User]:
        if not user_ids:
            return []
        result = await self._session.scalars(
            select(UserModel).where(UserModel.id.in_(user_ids))
        )
        return [user_model_to_entity(model) for model in result.all()]

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.scalar(
            select(UserModel).where(UserModel.email == email)
        )
        return user_model_to_entity(result) if result else None

    async def get_by_emails(self, emails: list[str]) -> list[User]:
        if not emails:
            return []
        result = await self._session.scalars(
            select(UserModel).where(UserModel.email.in_(emails))
        )
        return [user_model_to_entity(model) for model in result.all()]

    async def update(self, user: User) -> None:
        model = user_entity_to_model(user)
        await self._session.merge(model)

    async def get_by_in_bank_ids(self, in_bank_ids: list[str]) -> list[User]:
        if not in_bank_ids:
            return []
        result = await self._session.scalars(
            select(UserModel).where(UserModel.in_bank_id.in_(in_bank_ids))
        )
        return [user_model_to_entity(m) for m in result.all()]

    async def get_recommendation_fallback_candidates(
        self,
        *,
        current_user_id: UserId,
        viewed_in_bank_ids: set[str],
    ) -> list[User]:
        stmt = select(UserModel).where(UserModel.id != current_user_id.value)
        if viewed_in_bank_ids:
            stmt = stmt.where(UserModel.in_bank_id.not_in(viewed_in_bank_ids))

        result = await self._session.scalars(
            stmt.order_by(UserModel.created_at.desc(), UserModel.id.desc())
        )
        return [user_model_to_entity(model) for model in result.all()]

    async def count(self) -> int:
        return await self._session.scalar(select(func.count(UserModel.id))) or 0
