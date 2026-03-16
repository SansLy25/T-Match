from uuid import UUID

from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
    RecommendedUserOutput,
)
from src.application.interfaces.ml_service import MLRecommendation, MLService
from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.services import ReportSafetyService
from src.domain.recommendation.entities.viewed_profile import ViewedProfile
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId


class GetFeedUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        ml_service: MLService,
        report_safety: ReportSafetyService,
        feed_size: int,
        ml_top_k: int,
        report_restriction_threshold: int,
        report_restriction_window_minutes: int,
    ) -> None:
        self._uow = uow
        self._ml_service = ml_service
        self._report_safety = report_safety
        self._feed_size = feed_size
        self._ml_top_k = ml_top_k
        self._report_restriction_threshold = report_restriction_threshold
        self._report_restriction_window_minutes = report_restriction_window_minutes

    async def execute(self, dto: GetFeedInput) -> GetFeedOutput:
        user_id = UserId(dto.user_id)

        async with self._uow as uow:
            current_user = await uow.users.get_by_id(user_id)
            if current_user is None:
                return GetFeedOutput(candidates=[], ml_used=False)
            opposite_gender = Gender.FEMALE if current_user.gender == Gender.MALE else Gender.MALE

            await self._report_safety.ensure_user_is_not_banned_by_reports(
                user_reports=uow.user_reports,
                target_user_id=user_id,
                threshold=self._report_restriction_threshold,
                window_minutes=self._report_restriction_window_minutes,
            )

            ml_result = await self._ml_service.get_recommendations(
                in_bank_id=current_user.in_bank_id,
                top_k=self._ml_top_k,
            )

            viewed_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(user_id)
            excluded_ids = await self._get_excluded_ids(uow=uow, user_id=user_id)
            chosen_candidates_with_bank_ids: list[tuple[RecommendedUserOutput, str]]
            if ml_result.used:
                chosen_candidates_with_bank_ids = await self._build_ml_candidates(
                    opposite_gender=opposite_gender,
                    viewed_bank_ids=viewed_bank_ids,
                    excluded_ids=excluded_ids,
                    ml_recommendations=ml_result.recommendations,
                    uow=uow,
                )
            else:
                chosen_candidates_with_bank_ids = await self._build_fallback_candidates(
                    opposite_gender=opposite_gender,
                    current_user_id=user_id,
                    viewed_bank_ids=viewed_bank_ids,
                    excluded_ids=excluded_ids,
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
        opposite_gender: Gender,
        viewed_bank_ids: set[str],
        excluded_ids: set[UUID],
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
        restricted_ids = await self._get_restricted_candidate_ids(
            uow=uow,
            user_ids=[user.id.value for user in candidate_users],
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
                    tags=recommendation.candidate_user_tags,
                    explanation=recommendation.explanation_preview,
                ),
                user.in_bank_id,
            )
            for recommendation in fresh_recommendations
            if (user := candidate_users_by_bank_id.get(recommendation.in_bank_id)) is not None
            and user.gender == opposite_gender
            and user.id.value not in excluded_ids
            and user.id.value not in restricted_ids
        ][: self._feed_size]

    async def _build_fallback_candidates(
        self,
        *,
        opposite_gender: Gender,
        current_user_id: UserId,
        viewed_bank_ids: set[str],
        excluded_ids: set[UUID],
        uow: UnitOfWork,
    ) -> list[tuple[RecommendedUserOutput, str]]:
        fallback_users = await uow.users.get_recommendation_fallback_candidates(
            current_user_id=current_user_id,
            viewed_in_bank_ids=viewed_bank_ids,
        )
        restricted_ids = await self._get_restricted_candidate_ids(
            uow=uow,
            user_ids=[user.id.value for user in fallback_users],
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
                    tags=[],
                    explanation=[],
                ),
                user.in_bank_id,
            )
            for user in fallback_users
            if user.gender == opposite_gender
            and user.id.value not in excluded_ids
            and user.id.value not in restricted_ids
        ][: self._feed_size]

    async def _get_excluded_ids(self, *, uow: UnitOfWork, user_id: UserId) -> set[UUID]:
        acted_target_ids = await uow.user_actions.get_target_ids_by_actor_and_actions(
            actor_user_id=user_id,
            action_types={UserActionType.LIKE, UserActionType.DISLIKE, UserActionType.BLOCK},
        )
        blocked_by_others = await uow.user_actions.get_actor_ids_by_target_and_actions(
            target_user_id=user_id,
            action_types={UserActionType.BLOCK},
        )
        return acted_target_ids | blocked_by_others

    async def _get_restricted_candidate_ids(
        self,
        *,
        uow: UnitOfWork,
        user_ids: list[UUID],
    ) -> set[UUID]:
        return await self._report_safety.get_banned_user_ids(
            user_reports=uow.user_reports,
            user_ids=user_ids,
            threshold=self._report_restriction_threshold,
            window_minutes=self._report_restriction_window_minutes,
        )
