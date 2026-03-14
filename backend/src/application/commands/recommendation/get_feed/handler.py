from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
    RecommendedUserOutput,
)
from src.application.interfaces.uow import UnitOfWork
from src.domain.recommendation.entities.viewed_profile import ViewedProfile
from src.domain.recommendation.interfaces.ml_service import MLRecommendation, MLService
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId

_FEED_SIZE = 15
_ML_TOP_K = 50


class GetFeedUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        ml_service: MLService,
    ) -> None:
        self._uow = uow
        self._ml_service = ml_service

    async def execute(self, dto: GetFeedInput) -> GetFeedOutput:
        user_id = UserId(dto.user_id)

        async with self._uow as uow:
            current_user = await uow.users.get_by_id(user_id)
            if current_user is None:
                return GetFeedOutput(candidates=[])

            # 1. Get ML candidate in_bank_ids
            ml_recommendations = await self._ml_service.get_recommendations(
                in_bank_id=current_user.in_bank_id,
                top_k=_ML_TOP_K,
            )

            viewed_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(user_id)
            fresh_recommendations = [
                recommendation
                for recommendation in ml_recommendations
                if recommendation.in_bank_id not in viewed_bank_ids
            ]

            if not fresh_recommendations:
                return GetFeedOutput(candidates=[])

            candidate_users = await uow.users.get_by_in_bank_ids(
                [recommendation.in_bank_id for recommendation in fresh_recommendations]
            )
            candidate_users_by_bank_id = {
                candidate_user.in_bank_id: candidate_user
                for candidate_user in candidate_users
            }

            opposite_gender = Gender.FEMALE if current_user.gender == Gender.MALE else Gender.MALE
            filtered_recommendations: list[tuple[MLRecommendation, object]] = [
                (recommendation, candidate_user)
                for recommendation in fresh_recommendations
                if (candidate_user := candidate_users_by_bank_id.get(recommendation.in_bank_id)) is not None
                and candidate_user.gender == opposite_gender
            ]

            chosen_recommendations = filtered_recommendations[:_FEED_SIZE]

            if not chosen_recommendations:
                return GetFeedOutput(candidates=[])

            new_viewed = [
                ViewedProfile(user_id=user_id, viewed_in_bank_id=user.in_bank_id)
                for _, user in chosen_recommendations
            ]
            await uow.viewed_profiles.add_many(new_viewed)
            await uow.commit()

        return GetFeedOutput(
            candidates=[
                RecommendedUserOutput(
                    user_id=user.id.value,
                    first_name=user.first_name,
                    second_name=user.second_name,
                    age=user.age,
                    city=user.city,
                    description=user.description,
                    photo_file_keys=user.photo_file_keys,
                    explanation=recommendation.explanation_preview,
                )
                for recommendation, user in chosen_recommendations
            ]
        )
