from datetime import datetime
from typing import Protocol
from uuid import UUID

from src.domain.interaction.entities.user_report import UserReport
from src.domain.user.value_objects.user_id import UserId


class UserReportRepository(Protocol):
    async def add(self, report: UserReport) -> None: ...

    async def count_distinct_reporters_for_target_since(
        self,
        *,
        target_user_id: UserId,
        since: datetime,
    ) -> int: ...

    async def get_distinct_reporters_count_by_targets_since(
        self,
        *,
        user_ids: list[UUID],
        since: datetime,
    ) -> dict[UUID, int]: ...
