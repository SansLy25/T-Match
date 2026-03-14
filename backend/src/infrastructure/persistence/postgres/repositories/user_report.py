from datetime import datetime
from uuid import UUID

from sqlalchemy import distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.interaction.entities.user_report import UserReport
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.user_report import UserReportModel


class SqlAlchemyUserReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, report: UserReport) -> None:
        self._session.add(
            UserReportModel(
                reporter_user_id=report.reporter_user_id.value,
                target_user_id=report.target_user_id.value,
                reason=report.reason,
                comment=report.comment,
                created_at=report.created_at,
                updated_at=report.updated_at,
            )
        )

    async def count_distinct_reporters_for_target_since(
        self,
        *,
        target_user_id: UserId,
        since: datetime,
    ) -> int:
        stmt = select(func.count(distinct(UserReportModel.reporter_user_id))).where(
            UserReportModel.target_user_id == target_user_id.value,
            UserReportModel.created_at >= since,
        )
        return await self._session.scalar(stmt) or 0

    async def get_distinct_reporters_count_by_targets_since(
        self,
        *,
        user_ids: list[UUID],
        since: datetime,
    ) -> dict[UUID, int]:
        if not user_ids:
            return {}

        stmt = (
            select(
                UserReportModel.target_user_id,
                func.count(distinct(UserReportModel.reporter_user_id)),
            )
            .where(
                UserReportModel.target_user_id.in_(user_ids),
                UserReportModel.created_at >= since,
            )
            .group_by(UserReportModel.target_user_id)
        )
        result = await self._session.execute(stmt)
        return {target_user_id: reporters_count for target_user_id, reporters_count in result.all()}
