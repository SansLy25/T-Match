import pytest
from unittest.mock import AsyncMock
from uuid6 import uuid7

from src.domain.interaction.exceptions import (
    InvalidInteractionError,
    UserInteractionRestrictedError,
)
from src.domain.interaction.services import InteractionPolicyService, ReportSafetyService
from src.domain.user.value_objects.user_id import UserId


class TestInteractionPolicy:
    def test_rejects_interaction_with_unseen_target(self) -> None:
        policy = InteractionPolicyService()
        with pytest.raises(InvalidInteractionError):
            policy.ensure_target_was_seen(
                target_in_bank_id="target",
                seen_in_bank_ids={"other"},
            )

    def test_allows_interaction_with_seen_target(self) -> None:
        policy = InteractionPolicyService()
        policy.ensure_target_was_seen(
            target_in_bank_id="target",
            seen_in_bank_ids={"target", "other"},
        )

class TestReportSafetyService:
    def test_detects_ban_threshold(self) -> None:
        service = ReportSafetyService()
        assert service.is_banned(unique_reporters_count=5, threshold=5) is True
        assert service.is_banned(unique_reporters_count=4, threshold=5) is False

    def test_raises_when_ban_threshold_is_reached(self) -> None:
        service = ReportSafetyService()
        with pytest.raises(UserInteractionRestrictedError):
            service.ensure_user_is_not_banned(
                unique_reporters_count=5,
                threshold=5,
            )

    @pytest.mark.asyncio
    async def test_reads_reports_repository_for_single_user_check(self) -> None:
        service = ReportSafetyService()
        user_reports = AsyncMock()
        user_reports.count_distinct_reporters_for_target_since.return_value = 5

        with pytest.raises(UserInteractionRestrictedError):
            await service.ensure_user_is_not_banned_by_reports(
                user_reports=user_reports,
                target_user_id=UserId(uuid7()),
                threshold=5,
                window_minutes=10,
            )

        user_reports.count_distinct_reporters_for_target_since.assert_called_once()

    @pytest.mark.asyncio
    async def test_collects_banned_user_ids_from_repository(self) -> None:
        service = ReportSafetyService()
        user_reports = AsyncMock()
        user_reports.get_distinct_reporters_count_by_targets_since.return_value = {
            "user-1": 5,
            "user-2": 4,
        }

        result = await service.get_banned_user_ids(
            user_reports=user_reports,
            user_ids=["user-1", "user-2"],
            threshold=5,
            window_minutes=10,
        )

        assert result == {"user-1"}
