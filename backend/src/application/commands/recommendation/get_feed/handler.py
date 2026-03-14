from datetime import UTC, datetime, timedelta
from uuid import UUID

from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
    RecommendedUserOutput,
)
from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.services import InteractionPolicyService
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
        interaction_policy: InteractionPolicyService,
        feed_size: int,
        ml_top_k: int,
        report_restriction_threshold: int,
        report_restriction_window_hours: int,
    ) -> None:
        self._uow = uow
        self._ml_service = ml_service
        self._interaction_policy = interaction_policy
        self._feed_size = feed_size
        self._ml_top_k = ml_top_k
        self._report_restriction_threshold = report_restriction_threshold
        self._report_restriction_window_hours = report_restriction_window_hours

    async def execute(self, dto: GetFeedInput) -> GetFeedOutput:
        user_id = UserId(dto.user_id)

        async with self._uow as uow:
            current_user = await uow.users.get_by_id(user_id)
            if current_user is None:
                return GetFeedOutput(candidates=[], ml_used=False)

            reports_count = await uow.user_reports.count_distinct_reporters_for_target_since(
                target_user_id=user_id,
                since=datetime.now(UTC) - timedelta(hours=self._report_restriction_window_hours),
            )
            self._interaction_policy.ensure_user_can_interact(
                unique_reporters_count=reports_count,
                threshold=self._report_restriction_threshold,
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
                    current_user=current_user,
                    viewed_bank_ids=viewed_bank_ids,
                    excluded_ids=excluded_ids,
                    ml_recommendations=ml_result.recommendations,
                    uow=uow,
                )
            else:
                chosen_candidates_with_bank_ids = await self._build_fallback_candidates(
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
        current_user: User,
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
        opposite_gender = Gender.FEMALE if current_user.gender == Gender.MALE else Gender.MALE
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
                    explanation=[],
                ),
                user.in_bank_id,
            )
            for user in fallback_users
            if user.id.value not in excluded_ids and user.id.value not in restricted_ids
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
        if self._report_restriction_threshold <= 0:
            return set()

        report_counts = await uow.user_reports.get_distinct_reporters_count_by_targets_since(
            user_ids=user_ids,
            since=datetime.now(UTC) - timedelta(hours=self._report_restriction_window_hours),
        )
        return {
            user_id
            for user_id, reporters_count in report_counts.items()
            if self._interaction_policy.is_restricted_by_reports(
                unique_reporters_count=reporters_count,
                threshold=self._report_restriction_threshold,
            )
        }
