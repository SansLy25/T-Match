from dataclasses import dataclass
from uuid import UUID

from src.domain.interaction.enums import ReportReason


@dataclass(frozen=True)
class ReportUserInput:
    reporter_user_id: UUID
    target_user_id: UUID
    reason: ReportReason
    comment: str | None = None
