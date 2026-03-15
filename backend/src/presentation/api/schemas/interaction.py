from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.interaction.enums import ReportReason, UserActionType


class UserActionCreateSchema(BaseModel):
    target_user_id: UUID
    action: UserActionType


class UserActionResultSchema(BaseModel):
    is_match: bool
    match_id: UUID | None
    matched_user_id: UUID | None
    chat_id: UUID | None


class UserReportCreateSchema(BaseModel):
    target_user_id: UUID
    reason: ReportReason
    comment: str | None = Field(default=None, max_length=1000)


class MatchReadSchema(BaseModel):
    match_id: UUID
    matched_user_id: UUID
    first_name: str
    second_name: str
    age: int
    city: str
    description: str | None = None
    photo_file_keys: list[str] | None = None
    created_at: datetime
