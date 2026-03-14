from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.interaction.enums import ReportReason, UserActionType


class UserActionCreateSchema(BaseModel):
    target_user_id: UUID
    action: UserActionType


class UserReportCreateSchema(BaseModel):
    target_user_id: UUID
    reason: ReportReason
    comment: str | None = Field(default=None, max_length=1000)
