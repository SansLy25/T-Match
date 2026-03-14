import datetime
from dataclasses import dataclass

from src.domain.common.base import BaseEntity


@dataclass(kw_only=True)
class Transaction(BaseEntity):
    id: str  # transaction_rk
    user_bank_id: str  # party_rk
    date: datetime.datetime  # real_transaction_dttm
    merchant_type_code: str
    merchant_name: str
    category_name: str
