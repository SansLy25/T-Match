from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.services import ReportSafetyService
from src.domain.user.value_objects.user_id import UserId


class BaseChatActionUsecase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        report_safety: ReportSafetyService,
        restriction_threshold: int,
        restriction_window_minutes: int,
    ) -> None:
        self._uow = uow
        self._report_safety = report_safety
        self._restriction_threshold = restriction_threshold
        self._restriction_window_minutes = restriction_window_minutes

    async def _ensure_user_can_interact(self, *, user_id: UserId) -> None:
        await self._report_safety.ensure_user_is_not_banned_by_reports(
            user_reports=self._uow.user_reports,
            target_user_id=user_id,
            threshold=self._restriction_threshold,
            window_minutes=self._restriction_window_minutes,
        )
