from sqlalchemy import ARRAY, String
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.user.enums import Gender
from src.infrastructure.persistence.postgres.models.base import Base


class UserModel(Base):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(String)
    second_name: Mapped[str] = mapped_column(String)
    gender: Mapped[Gender] = mapped_column()
    in_bank_id: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String, unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(nullable=True, default=None)
    photo_file_keys: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True, default=None)
