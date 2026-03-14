from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.recommendation.entities.viewed_profile import ViewedProfile
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.viewed_profile import ViewedProfileModel


class SqlAlchemyViewedProfileRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many(self, profiles: list[ViewedProfile]) -> None:
        for profile in profiles:
            model = ViewedProfileModel(
                user_id=profile.user_id.value,
                viewed_in_bank_id=profile.viewed_in_bank_id,
            )
            self._session.add(model)

    async def get_viewed_in_bank_ids(self, user_id: UserId) -> set[str]:
        result = await self._session.scalars(
            select(ViewedProfileModel.viewed_in_bank_id).where(
                ViewedProfileModel.user_id == user_id.value
            )
        )
        return set(result.all())
