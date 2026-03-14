import pytest

from src.domain.interaction.exceptions import (
    InvalidInteractionError,
    UserInteractionRestrictedError,
)
from src.domain.interaction.services import InteractionPolicyService
from tests.unit.application.fixtures import make_user


class TestInteractionPolicy:
    def test_detects_report_restriction(self) -> None:
        policy = InteractionPolicyService()
        assert policy.is_restricted_by_reports(unique_reporters_count=5, threshold=5) is True
        assert policy.is_restricted_by_reports(unique_reporters_count=4, threshold=5) is False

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

    def test_raises_when_report_threshold_is_reached(self) -> None:
        policy = InteractionPolicyService()
        with pytest.raises(UserInteractionRestrictedError):
            policy.ensure_user_can_interact(
                unique_reporters_count=5,
                threshold=5,
            )
