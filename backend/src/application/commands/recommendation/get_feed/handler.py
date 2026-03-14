from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
    RecommendedUserOutput,
)
from src.application.interfaces.uow import UnitOfWork
from src.domain.recommendation.entities.viewed_profile import ViewedProfile
from src.domain.recommendation.interfaces.ml_service import MLRecommendation, MLService
from src.domain.user.entities.user import User
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId


class GetFeedUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        ml_service: MLService,
        feed_size: int,
        ml_top_k: int,
    ) -> None:
        self._uow = uow
        self._ml_service = ml_service
        self._feed_size = feed_size
        self._ml_top_k = ml_top_k

    async def execute(self, dto: GetFeedInput) -> GetFeedOutput:
        user_id = UserId(dto.user_id)

        async with self._uow as uow:
            current_user = await uow.users.get_by_id(user_id)
            if current_user is None:
                return GetFeedOutput(candidates=[], ml_used=False)

            ml_result = await self._ml_service.get_recommendations(
                in_bank_id=current_user.in_bank_id,
                top_k=self._ml_top_k,
            )

            viewed_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(user_id)
            chosen_candidates_with_bank_ids: list[tuple[RecommendedUserOutput, str]]

            if ml_result.used:
                chosen_candidates_with_bank_ids = await self._build_ml_candidates(
                    current_user=current_user,
                    viewed_bank_ids=viewed_bank_ids,
                    ml_recommendations=ml_result.recommendations,
                    uow=uow,
                )
            else:
                chosen_candidates_with_bank_ids = await self._build_fallback_candidates(
                    current_user_id=user_id,
                    viewed_bank_ids=viewed_bank_ids,
                    uow=uow,
                )

            if not chosen_candidates_with_bank_ids:
                return GetFeedOutput(candidates=[], ml_used=ml_result.used)

            new_viewed = [
                ViewedProfile(user_id=user_id, viewed_in_bank_id=in_bank_id)
                for _, in_bank_id in chosen_candidates_with_bank_ids
            ]
            await uow.viewed_profiles.add_many(new_viewed)
            await uow.commit()

        return GetFeedOutput(
            candidates=[candidate for candidate, _ in chosen_candidates_with_bank_ids],
            ml_used=ml_result.used,
        )

    async def _build_ml_candidates(
        self,
        *,
        current_user: User,
        viewed_bank_ids: set[str],
        ml_recommendations: list[MLRecommendation],
        uow: UnitOfWork,
    ) -> list[tuple[RecommendedUserOutput, str]]:
        fresh_recommendations = [
            recommendation
            for recommendation in ml_recommendations
            if recommendation.in_bank_id not in viewed_bank_ids
        ]
        if not fresh_recommendations:
            return []

        candidate_users = await uow.users.get_by_in_bank_ids(
            [recommendation.in_bank_id for recommendation in fresh_recommendations]
        )
        candidate_users_by_bank_id = {
            candidate_user.in_bank_id: candidate_user
            for candidate_user in candidate_users
        }
        opposite_gender = Gender.FEMALE if current_user.gender == Gender.MALE else Gender.MALE

        return [
            (
                RecommendedUserOutput(
                    user_id=user.id.value,
                    first_name=user.first_name,
                    second_name=user.second_name,
                    age=user.age,
                    city=user.city,
                    description=user.description,
                    photo_file_keys=user.photo_file_keys,
                    explanation=recommendation.explanation_preview,
                ),
                user.in_bank_id,
            )
            for recommendation in fresh_recommendations
            if (user := candidate_users_by_bank_id.get(recommendation.in_bank_id)) is not None
            and user.gender == opposite_gender
        ][: self._feed_size]

    async def _build_fallback_candidates(
        self,
        *,
        current_user_id: UserId,
        viewed_bank_ids: set[str],
        uow: UnitOfWork,
    ) -> list[tuple[RecommendedUserOutput, str]]:
        fallback_users = await uow.users.get_recommendation_fallback_candidates(
            current_user_id=current_user_id,
            viewed_in_bank_ids=viewed_bank_ids,
        )
        return [
            (
                RecommendedUserOutput(
                    user_id=user.id.value,
                    first_name=user.first_name,
                    second_name=user.second_name,
                    age=user.age,
                    city=user.city,
                    description=user.description,
                    photo_file_keys=user.photo_file_keys,
                    explanation=[],
                ),
                user.in_bank_id,
            )
            for user in fallback_users
        ][:self._ml_top_k]
