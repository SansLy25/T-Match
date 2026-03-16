from src.application.commands.interaction.report_user.dto import ReportUserInput
from src.application.interfaces.ml_service import EventType, MLService
from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.entities.user_report import UserReport
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.services import AuditEventService, InteractionPolicyService, ReportSafetyService
from src.domain.user.exceptions import UserNotFoundError
from src.domain.user.value_objects.user_id import UserId


class ReportUserUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        ml_service: MLService,
        audit_event_service: AuditEventService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        restriction_threshold: int,
        restriction_window_minutes: int,
    ) -> None:
        self._uow = uow
        self._ml_service = ml_service
        self._audit_event_service = audit_event_service
        self._interaction_policy = interaction_policy
        self._report_safety = report_safety
        self._restriction_threshold = restriction_threshold
        self._restriction_window_minutes = restriction_window_minutes

    async def execute(self, dto: ReportUserInput) -> None:
        reporter_user_id = UserId(dto.reporter_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow as uow:
            reporter = await uow.users.get_by_id(reporter_user_id)
            if reporter is None:
                msg = "User not found"
                raise UserNotFoundError(msg)

            target = await uow.users.get_by_id(target_user_id)
            if target is None:
                msg = "Target user not found"
                raise UserNotFoundError(msg)

            seen_in_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(reporter_user_id)
            self._interaction_policy.ensure_target_was_seen(
                target_in_bank_id=target.in_bank_id,
                seen_in_bank_ids=seen_in_bank_ids,
            )

            await self._report_safety.ensure_user_is_not_banned_by_reports(
                user_reports=uow.user_reports,
                target_user_id=reporter_user_id,
                threshold=self._restriction_threshold,
                window_minutes=self._restriction_window_minutes,
            )

            report = UserReport.create(
                reporter_user_id=reporter_user_id,
                target_user_id=target_user_id,
                reason=dto.reason,
                comment=dto.comment,
            )
            await uow.user_reports.add(report)

            # Hide the reported profile from the reporter immediately.
            await uow.user_actions.upsert(
                UserAction.create(
                    actor_user_id=reporter_user_id,
                    target_user_id=target_user_id,
                    action_type=UserActionType.BLOCK,
                )
            )
            await uow.audit_events.add(
                self._audit_event_service.build_report_event(
                    owner_user_id=reporter_user_id,
                    target_name=f"{target.first_name} {target.second_name}",
                )
            )
            await uow.commit()

        await self._ml_service.send_event(
            EventType.REPORT,
            reporter.in_bank_id,
            target.in_bank_id,
        )
