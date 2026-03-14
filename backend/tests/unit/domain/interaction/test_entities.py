import pytest

from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.entities.user_report import UserReport
from src.domain.interaction.enums import ReportReason, UserActionType
from src.domain.interaction.exceptions import InvalidInteractionError
from tests.unit.application.fixtures import make_user


class TestUserActionEntity:
    def test_creates_action_for_distinct_users(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="other")

        action = UserAction.create(
            actor_user_id=actor.id,
            target_user_id=target.id,
            action_type=UserActionType.LIKE,
        )

        assert action.actor_user_id == actor.id
        assert action.target_user_id == target.id
        assert action.action_type == UserActionType.LIKE

    def test_rejects_self_action(self) -> None:
        actor = make_user()

        with pytest.raises(InvalidInteractionError):
            UserAction.create(
                actor_user_id=actor.id,
                target_user_id=actor.id,
                action_type=UserActionType.BLOCK,
            )


class TestUserReportEntity:
    def test_creates_report_for_distinct_users(self) -> None:
        reporter = make_user()
        target = make_user(email="target@example.com", in_bank_id="other")

        report = UserReport.create(
            reporter_user_id=reporter.id,
            target_user_id=target.id,
            reason=ReportReason.SPAM,
            comment="spam",
        )

        assert report.reporter_user_id == reporter.id
        assert report.target_user_id == target.id
        assert report.reason == ReportReason.SPAM
        assert report.comment == "spam"

    def test_rejects_self_report(self) -> None:
        reporter = make_user()

        with pytest.raises(InvalidInteractionError):
            UserReport.create(
                reporter_user_id=reporter.id,
                target_user_id=reporter.id,
                reason=ReportReason.HARASSMENT,
                comment=None,
            )
