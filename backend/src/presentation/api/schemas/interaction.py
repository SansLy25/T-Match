from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.interaction.enums import AuditEventType, ReportReason


class InteractionTargetSchema(BaseModel):
    target_user_id: UUID = Field(description="Идентификатор пользователя, с которым выполняется действие.")


class LikeUserResultSchema(BaseModel):
    is_match: bool = Field(description="`true`, если после лайка произошёл взаимный мэтч.")
    match_id: UUID | None = Field(
        default=None,
        description="Идентификатор мэтча. Заполняется только при взаимном лайке.",
    )
    matched_user_id: UUID | None = Field(
        default=None,
        description="Идентификатор пользователя, с которым произошёл мэтч.",
    )
    chat_id: UUID | None = Field(
        default=None,
        description="Идентификатор созданного чата. Заполняется только при взаимном лайке.",
    )


class UserReportCreateSchema(BaseModel):
    target_user_id: UUID = Field(description="Идентификатор пользователя, на которого отправляется жалоба.")
    reason: ReportReason = Field(description="Категория жалобы.")
    comment: str | None = Field(
        default=None,
        max_length=1000,
        description="Дополнительный комментарий к жалобе.",
    )


class MatchReadSchema(BaseModel):
    match_id: UUID = Field(description="Идентификатор мэтча.")
    matched_user_id: UUID = Field(description="Идентификатор пользователя, с которым произошёл мэтч.")
    first_name: str = Field(description="Имя пользователя, с которым произошёл мэтч.")
    second_name: str = Field(description="Фамилия пользователя, с которым произошёл мэтч.")
    age: int = Field(description="Возраст пользователя, с которым произошёл мэтч.")
    city: str = Field(description="Город пользователя, с которым произошёл мэтч.")
    description: str | None = Field(default=None, description="Описание профиля пользователя.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Ключи фотографий пользователя в файловом хранилище.",
    )
    created_at: datetime = Field(description="Дата и время создания мэтча.")


class IncomingLikeReadSchema(BaseModel):
    liked_by_user_id: UUID = Field(description="Идентификатор пользователя, который поставил лайк.")
    first_name: str = Field(description="Имя пользователя, который поставил лайк.")
    second_name: str = Field(description="Фамилия пользователя, который поставил лайк.")
    age: int = Field(description="Возраст пользователя, который поставил лайк.")
    city: str = Field(description="Город пользователя, который поставил лайк.")
    description: str | None = Field(default=None, description="Описание профиля пользователя.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Ключи фотографий пользователя в файловом хранилище.",
    )
    created_at: datetime = Field(description="Дата и время, когда пользователь поставил лайк.")


class AuditEventReadSchema(BaseModel):
    event_type: AuditEventType = Field(description="Тип события в истории взаимодействий.")
    title: str = Field(description="Короткое название события для отображения в интерфейсе.")
    description: str = Field(description="Подробное описание события от лица текущего пользователя.")
    created_at: datetime = Field(description="Дата и время, когда событие произошло.")
