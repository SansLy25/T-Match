from uuid import UUID

from sqlalchemy import Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.interaction.enums import UserActionType
from src.infrastructure.persistence.postgres.models.base import Base


class UserActionModel(Base):
    __tablename__ = "user_actions"
    __table_args__ = (
        UniqueConstraint("actor_user_id", "target_user_id", name="uq_user_actions_actor_target"),
    )

    actor_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    action_type: Mapped[UserActionType] = mapped_column(
        Enum(UserActionType, name="user_action_type"),
        nullable=False,
    )
