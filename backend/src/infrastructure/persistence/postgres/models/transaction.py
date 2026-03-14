import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.postgres.models.base import Base


class TransactionModel(Base):
    __tablename__: str = "transactions"  # pyright: ignore[reportIncompatibleVariableOverride]

    id: Mapped[str] = mapped_column(String, primary_key=True) # pyright: ignore[reportIncompatibleVariableOverride]
    user_bank_id: Mapped[str] = mapped_column(String, index=True)
    date: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    merchant_type_code: Mapped[str] = mapped_column(String)
    merchant_name: Mapped[str] = mapped_column(String)
    category_name: Mapped[str] = mapped_column(String)
