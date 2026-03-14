from typing import Protocol

from src.domain.user.entities.transaction import Transaction


class TransactionProvider(Protocol):
    async def get_transactions_for_bank_id(self, in_bank_id: str) -> list[Transaction]:
        ...