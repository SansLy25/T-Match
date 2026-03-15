import pytest
from uuid import uuid4

from src.domain.chat.entities.chat import Chat
from src.domain.chat.entities.message import ChatMessage
from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError, ChatMessageValidationError
from src.domain.interaction.entities.match import Match
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.entities.user_report import UserReport
from src.domain.interaction.enums import ReportReason, UserActionType
from src.domain.interaction.exceptions import InvalidInteractionError, InvalidMatchError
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


class TestMatchEntity:
    def test_rejects_match_for_same_user(self) -> None:
        user = make_user()

        with pytest.raises(InvalidMatchError):
            Match.create(first_user_id=user.id, second_user_id=user.id)


class TestChatEntity:
    def test_get_counterparty_rejects_non_participant(self) -> None:
        first = make_user()
        second = make_user(email="second@example.com", in_bank_id="second")
        third = make_user(email="third@example.com", in_bank_id="third")
        chat = Chat.create(first_user_id=first.id, second_user_id=second.id)

        with pytest.raises(ChatAccessDeniedError):
            chat.get_counterparty_id(third.id)

    def test_ensure_writable_rejects_closed_chat(self) -> None:
        first = make_user()
        second = make_user(email="second@example.com", in_bank_id="second")
        chat = Chat.create(first_user_id=first.id, second_user_id=second.id)
        chat.status = ChatStatus.BLOCKED

        with pytest.raises(ChatClosedError):
            chat.ensure_writable()


class TestChatMessageEntity:
    def test_rejects_empty_text(self) -> None:
        sender = make_user()

        with pytest.raises(ChatMessageValidationError):
            ChatMessage(
                chat_id=uuid4(),
                sender_user_id=sender.id,
                text="   ",
            )
