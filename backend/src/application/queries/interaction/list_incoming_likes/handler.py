from src.application.interfaces.uow import UnitOfWork
from src.application.queries.interaction.list_incoming_likes.dto import (
    IncomingLikeOutput,
    ListIncomingLikesInput,
)
from src.application.queries.interaction.list_incoming_likes.interface import (
    ListIncomingLikesQueryHandlerInterface,
)
from src.domain.recommendation.entities.viewed_profile import ViewedProfile
from src.domain.user.value_objects.user_id import UserId


class ListIncomingLikesUsecase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        query_handler: ListIncomingLikesQueryHandlerInterface,
    ) -> None:
        self._uow = uow
        self._query_handler = query_handler

    async def execute(self, dto: ListIncomingLikesInput) -> list[IncomingLikeOutput]:
        user_id = UserId(dto.user_id)

        async with self._uow:
            likes = await self._query_handler.execute(dto)
            if not likes:
                return []

            already_viewed = await self._uow.viewed_profiles.get_viewed_in_bank_ids(user_id)
            newly_viewed = [
                ViewedProfile(user_id=user_id, viewed_in_bank_id=like.liked_by_user_in_bank_id)
                for like in likes
                if like.liked_by_user_in_bank_id not in already_viewed
            ]
            if newly_viewed:
                await self._uow.viewed_profiles.add_many(newly_viewed)
                await self._uow.commit()

        return likes
