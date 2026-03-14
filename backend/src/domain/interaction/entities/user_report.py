from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.common.base import BaseEntity
from src.domain.interaction.enums import ReportReason
from src.domain.interaction.exceptions import InvalidInteractionError

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class UserReport(BaseEntity):
    reporter_user_id: "UserId"
    target_user_id: "UserId"
    reason: ReportReason
    comment: str | None = None

    def __post_init__(self) -> None:
        if self.reporter_user_id == self.target_user_id:
            msg = "User cannot report themselves"
            raise InvalidInteractionError(msg)

    @classmethod
    def create(
        cls,
        *,
        reporter_user_id: "UserId",
        target_user_id: "UserId",
        reason: ReportReason,
        comment: str | None = None,
    ) -> "UserReport":
        return cls(
            reporter_user_id=reporter_user_id,
            target_user_id=target_user_id,
            reason=reason,
            comment=comment,
        )
