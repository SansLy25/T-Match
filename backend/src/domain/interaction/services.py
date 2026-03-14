from datetime import UTC, datetime, timedelta
from uuid import UUID

from src.domain.interaction.exceptions import InvalidInteractionError, UserInteractionRestrictedError
from src.domain.interaction.interfaces.user_report_repository import UserReportRepository
from src.domain.user.value_objects.user_id import UserId


class InteractionPolicyService:
    def ensure_target_was_seen(
        self,
        *,
        target_in_bank_id: str,
        seen_in_bank_ids: set[str],
    ) -> None:
        if target_in_bank_id in seen_in_bank_ids:
            return

        msg = "User can interact only with a profile that was already shown in the feed"
        raise InvalidInteractionError(msg)


class ReportSafetyService:
    def is_banned(
        self,
        *,
        unique_reporters_count: int,
        threshold: int,
    ) -> bool:
        return threshold > 0 and unique_reporters_count >= threshold

    def ensure_user_is_not_banned(
        self,
        *,
        unique_reporters_count: int,
        threshold: int,
    ) -> None:
        if self.is_banned(
            unique_reporters_count=unique_reporters_count,
            threshold=threshold,
        ):
            msg = "User is temporarily banned because of recent reports"
            raise UserInteractionRestrictedError(msg)

    async def ensure_user_is_not_banned_by_reports(
        self,
        *,
        user_reports: UserReportRepository,
        target_user_id: UserId,
        threshold: int,
        window_minutes: int,
    ) -> None:
        unique_reporters_count = await user_reports.count_distinct_reporters_for_target_since(
            target_user_id=target_user_id,
            since=datetime.now(UTC) - timedelta(minutes=window_minutes),
        )
        self.ensure_user_is_not_banned(
            unique_reporters_count=unique_reporters_count,
            threshold=threshold,
        )

    async def get_banned_user_ids(
        self,
        *,
        user_reports: UserReportRepository,
        user_ids: list[UUID],
        threshold: int,
        window_minutes: int,
    ) -> set[UUID]:
        if threshold <= 0:
            return set()

        report_counts = await user_reports.get_distinct_reporters_count_by_targets_since(
            user_ids=user_ids,
            since=datetime.now(UTC) - timedelta(minutes=window_minutes),
        )
        return {
            user_id
            for user_id, reporters_count in report_counts.items()
            if self.is_banned(
                unique_reporters_count=reporters_count,
                threshold=threshold,
            )
        }
