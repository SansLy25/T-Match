from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.application.commands.recommendation.get_feed.dto import GetFeedInput, GetFeedOutput
from src.application.commands.recommendation.get_feed.handler import GetFeedUsecase
from src.domain.interaction.exceptions import UserInteractionRestrictedError
from src.domain.interaction.services import ReportSafetyService
from src.application.interfaces.ml_service import MLRecommendation, MLRecommendationResult
from src.domain.user.enums import Gender
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


def make_ml_service(recommendations: list[MLRecommendation], *, used: bool = True) -> MagicMock:
    ml = MagicMock()
    ml.get_recommendations = AsyncMock(
        return_value=MLRecommendationResult(used=used, recommendations=recommendations)
    )
    ml.ingest_transactions = AsyncMock()
    return ml


class TestGetFeedUsecase:
    async def test_returns_opposite_gender_candidates(self) -> None:
        """Female user gets only male candidates."""
        female_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")
        male_user = make_user(gender=Gender.MALE, in_bank_id="M001")
        another_female = make_user(gender=Gender.FEMALE, in_bank_id="F002")

        uow = mock_uow()
        uow.users.get_by_id.return_value = female_user
        uow.users.get_by_in_bank_ids.return_value = [male_user, another_female]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["same tastes"],
                    candidate_user_tags=["coffee", "travel"],
                ),
                MLRecommendation(
                    in_bank_id="F002",
                    explanation_preview=["ignored"],
                    candidate_user_tags=["ignored"],
                ),
            ]
        )
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )
        result = await usecase.execute(GetFeedInput(user_id=female_user.id.value))

        assert isinstance(result, GetFeedOutput)
        assert result.ml_used is True
        assert len(result.candidates) == 1
        assert result.candidates[0].first_name == male_user.first_name
        assert result.candidates[0].tags == ["coffee", "travel"]
        assert result.candidates[0].explanation == ["same tastes"]

    async def test_excludes_already_viewed_candidates(self) -> None:
        """Previously viewed candidates are not returned."""
        other_male = make_user(gender=Gender.MALE, in_bank_id="M002")
        female_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")

        uow = mock_uow()
        uow.users.get_by_id.return_value = female_user
        # Only M002 passes filter (M001 already viewed)
        uow.users.get_by_in_bank_ids.return_value = [other_male]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {"M001"}
        uow.viewed_profiles.add_many = AsyncMock()

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["viewed"],
                    candidate_user_tags=["old"],
                ),
                MLRecommendation(
                    in_bank_id="M002",
                    explanation_preview=["fresh"],
                    candidate_user_tags=["new"],
                ),
            ]
        )
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=female_user.id.value))

        assert len(result.candidates) == 1
        assert result.candidates[0].first_name == other_male.first_name
        # Confirm M001 was removed before calling get_by_in_bank_ids
        uow.users.get_by_in_bank_ids.assert_called_once_with(["M002"])

    async def test_marks_returned_candidates_as_viewed(self) -> None:
        """Candidates that get included in the feed are marked as viewed."""
        male_user = make_user(gender=Gender.MALE, in_bank_id="M001")
        female_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")

        uow = mock_uow()
        uow.users.get_by_id.return_value = female_user
        uow.users.get_by_in_bank_ids.return_value = [male_user]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["new"],
                    candidate_user_tags=["tag-1"],
                )
            ]
        )
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        await usecase.execute(GetFeedInput(user_id=female_user.id.value))

        uow.viewed_profiles.add_many.assert_called_once()
        added = uow.viewed_profiles.add_many.call_args[0][0]
        assert len(added) == 1
        assert added[0].viewed_in_bank_id == "M001"
        uow.commit.assert_called_once()

    async def test_returns_empty_when_user_not_found(self) -> None:
        uow = mock_uow()
        uow.users.get_by_id.return_value = None
        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["unused"],
                    candidate_user_tags=["unused"],
                )
            ]
        )

        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )
        result = await usecase.execute(GetFeedInput(user_id=uuid4()))

        assert result.candidates == []
        assert result.ml_used is False
        ml.get_recommendations.assert_not_called()

    async def test_returns_empty_when_ml_returns_no_candidates(self) -> None:
        female_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")

        uow = mock_uow()
        uow.users.get_by_id.return_value = female_user
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()

        ml = make_ml_service(recommendations=[])
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=female_user.id.value))

        assert result.candidates == []
        assert result.ml_used is True
        uow.viewed_profiles.add_many.assert_not_called()

    async def test_limits_results_to_15(self) -> None:
        """Feed is capped at 15 candidates max."""
        female_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")
        male_candidates = [make_user(gender=Gender.MALE, in_bank_id=f"M{i:03d}") for i in range(20)]

        uow = mock_uow()
        uow.users.get_by_id.return_value = female_user
        uow.users.get_by_in_bank_ids.return_value = male_candidates
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id=f"M{i:03d}",
                    explanation_preview=[f"reason-{i}"],
                    candidate_user_tags=[f"tag-{i}"],
                )
                for i in range(20)
            ]
        )
        ml.get_recommendations.return_value = MLRecommendationResult(
            used=True,
            recommendations=[
                MLRecommendation(
                    in_bank_id=f"M{i:03d}",
                    explanation_preview=[f"reason-{i}"],
                    candidate_user_tags=[f"tag-{i}"],
                )
                for i in range(20)
            ]
        )
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=female_user.id.value))

        assert len(result.candidates) == 15

    async def test_fallback_returns_only_opposite_gender_candidates_when_ml_is_unavailable(self) -> None:
        current_user = make_user(gender=Gender.MALE, in_bank_id="M001")
        first_candidate = make_user(first_name="Anna", gender=Gender.FEMALE, in_bank_id="F001")
        second_candidate = make_user(first_name="Oleg", gender=Gender.MALE, in_bank_id="M002")

        uow = mock_uow()
        uow.users.get_by_id.return_value = current_user
        uow.users.get_recommendation_fallback_candidates.return_value = [first_candidate, second_candidate]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()

        ml = make_ml_service(recommendations=[], used=False)
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=current_user.id.value))

        assert result.ml_used is False
        assert [candidate.first_name for candidate in result.candidates] == ["Anna"]
        assert all(candidate.tags == [] for candidate in result.candidates)
        assert all(candidate.explanation == [] for candidate in result.candidates)

    async def test_excludes_users_with_existing_actions_or_blocks(self) -> None:
        current_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")
        liked_candidate = make_user(gender=Gender.MALE, in_bank_id="M001")
        blocked_candidate = make_user(gender=Gender.MALE, in_bank_id="M002")
        fresh_candidate = make_user(gender=Gender.MALE, in_bank_id="M003")

        uow = mock_uow()
        uow.users.get_by_id.return_value = current_user
        uow.users.get_by_in_bank_ids.return_value = [liked_candidate, blocked_candidate, fresh_candidate]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = {liked_candidate.id.value}
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = {blocked_candidate.id.value}
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {}

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["liked"],
                    candidate_user_tags=["liked"],
                ),
                MLRecommendation(
                    in_bank_id="M002",
                    explanation_preview=["blocked"],
                    candidate_user_tags=["blocked"],
                ),
                MLRecommendation(
                    in_bank_id="M003",
                    explanation_preview=["fresh"],
                    candidate_user_tags=["fresh"],
                ),
            ]
        )
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=current_user.id.value))

        assert [candidate.user_id for candidate in result.candidates] == [fresh_candidate.id.value]

    async def test_raises_when_current_user_is_restricted(self) -> None:
        current_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")
        uow = mock_uow()
        uow.users.get_by_id.return_value = current_user
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5

        ml = make_ml_service(recommendations=[])
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(GetFeedInput(user_id=current_user.id.value))

        ml.get_recommendations.assert_not_called()

    async def test_excludes_report_restricted_candidates(self) -> None:
        current_user = make_user(gender=Gender.FEMALE, in_bank_id="F001")
        restricted_candidate = make_user(gender=Gender.MALE, in_bank_id="M001")
        fresh_candidate = make_user(gender=Gender.MALE, in_bank_id="M002")

        uow = mock_uow()
        uow.users.get_by_id.return_value = current_user
        uow.users.get_by_in_bank_ids.return_value = [restricted_candidate, fresh_candidate]
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        uow.viewed_profiles.add_many = AsyncMock()
        uow.user_actions.get_target_ids_by_actor_and_actions.return_value = set()
        uow.user_actions.get_actor_ids_by_target_and_actions.return_value = set()
        uow.user_reports.get_distinct_reporters_count_by_targets_since.return_value = {
            restricted_candidate.id.value: 5,
            fresh_candidate.id.value: 1,
        }

        ml = make_ml_service(
            recommendations=[
                MLRecommendation(
                    in_bank_id="M001",
                    explanation_preview=["restricted"],
                    candidate_user_tags=["restricted"],
                ),
                MLRecommendation(
                    in_bank_id="M002",
                    explanation_preview=["fresh"],
                    candidate_user_tags=["fresh"],
                ),
            ]
        )
        usecase = GetFeedUsecase(
            uow=uow,
            ml_service=ml,
            report_safety=ReportSafetyService(),
            feed_size=15,
            ml_top_k=50,
            report_restriction_threshold=5,
            report_restriction_window_minutes=10,
        )

        result = await usecase.execute(GetFeedInput(user_id=current_user.id.value))

        assert [candidate.user_id for candidate in result.candidates] == [fresh_candidate.id.value]
