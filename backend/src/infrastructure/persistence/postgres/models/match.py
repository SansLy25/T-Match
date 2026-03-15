from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.postgres.models.base import Base


class MatchModel(Base):
    __tablename__ = "matches"
    __table_args__ = (
        UniqueConstraint("first_user_id", "second_user_id", name="uq_matches_first_user_id"),
        CheckConstraint("first_user_id <> second_user_id", name="match_users_are_distinct"),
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
