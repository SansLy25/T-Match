from unittest.mock import AsyncMock

import pytest

from src.application.commands.interaction.report_user.dto import ReportUserInput
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.application.interfaces.ml_service import EventType, MLService
from src.domain.interaction.exceptions import InvalidInteractionError, UserInteractionRestrictedError
from src.domain.interaction.enums import AuditEventType, ReportReason, UserActionType
from src.domain.interaction.services import AuditEventService, InteractionPolicyService, ReportSafetyService
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestReportUserUsecase:
    async def test_creates_report_and_block(self) -> None:
        reporter = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[reporter, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = ReportUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=AuditEventService(),
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        await usecase.execute(
            ReportUserInput(
                reporter_user_id=reporter.id.value,
                target_user_id=target.id.value,
                reason=ReportReason.SPAM,
                comment="spam profile",
            )
        )

        uow.user_reports.count_distinct_reporters_for_target_since.assert_called_once()
        uow.user_reports.add.assert_called_once()
        uow.user_actions.upsert.assert_called_once()
        saved_action = uow.user_actions.upsert.call_args[0][0]
        assert saved_action.action_type == UserActionType.BLOCK
        uow.audit_events.add.assert_awaited_once()
        saved_event = uow.audit_events.add.await_args.args[0]
        assert saved_event.event_type == AuditEventType.REPORT
        uow.commit.assert_called_once()
        ml_service.send_event.assert_awaited_once_with(
            EventType.REPORT,
            reporter.in_bank_id,
            target.in_bank_id,
        )

    async def test_rejects_self_report(self) -> None:
        reporter = make_user()
        uow = mock_uow()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()
        usecase = ReportUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=AuditEventService(),
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                ReportUserInput(
                    reporter_user_id=reporter.id.value,
                    target_user_id=reporter.id.value,
                    reason=ReportReason.SPAM,
                    comment=None,
                )
            )

        uow.user_reports.add.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_rejects_restricted_reporter(self) -> None:
        reporter = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[reporter, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = ReportUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=AuditEventService(),
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                ReportUserInput(
                    reporter_user_id=reporter.id.value,
                    target_user_id=target.id.value,
                    reason=ReportReason.HARASSMENT,
                    comment=None,
                )
            )

        uow.user_reports.add.assert_not_called()
        uow.user_actions.upsert.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_rejects_report_for_unseen_target(self) -> None:
        reporter = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[reporter, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = ReportUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=AuditEventService(),
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                ReportUserInput(
                    reporter_user_id=reporter.id.value,
                    target_user_id=target.id.value,
                    reason=ReportReason.SPAM,
                    comment=None,
                )
            )

        uow.user_reports.add.assert_not_called()
        uow.user_actions.upsert.assert_not_called()
        ml_service.send_event.assert_not_called()
