from uuid import UUID

from sqlalchemy import Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.chat.enums import ChatStatus
from src.infrastructure.persistence.postgres.models.base import Base


class ChatModel(Base):
    __tablename__ = "chats"
    __table_args__ = (
        UniqueConstraint("first_user_id", "second_user_id", name="uq_chats_first_user_id"),
    )

    first_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    second_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[ChatStatus] = mapped_column(
        Enum(ChatStatus, name="chat_status"),
        default=ChatStatus.OPEN,
        nullable=False,
    )
    blocked_by_user_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        default=None,
    )
