from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.postgres.models.base import Base


class UserModel(Base):
    __tablename__ = "users"

    first_name: Mapped[str]
    second_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    avatar_file_key: Mapped[str | None] = mapped_column(nullable=True, default=None)
