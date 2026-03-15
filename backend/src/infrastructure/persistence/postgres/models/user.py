from sqlalchemy import ARRAY, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.user.enums import Gender
from src.infrastructure.persistence.postgres.models.base import Base


class UserModel(Base):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(String)
    second_name: Mapped[str] = mapped_column(String)
    gender: Mapped[Gender] = mapped_column()
    age: Mapped[int] = mapped_column(Integer)
    city: Mapped[str] = mapped_column(String)
    in_bank_id: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String, unique=True)
    public_key: Mapped[str] = mapped_column(String)
    password_hash: Mapped[str] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(nullable=True, default=None)
    photo_file_keys: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True, default=None)
    android_push_token: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
