from dataclasses import dataclass
from typing import override

from src.application.interfaces.transaction_provider import TransactionProvider
from src.domain.user.entities.transaction import Transaction
from src.infrastructure.persistence.postgres.repositories.transaction import TransactionRepository

@dataclass
class DBTransactionProvider(TransactionProvider):
    """
    Мок для MVP, в реальности получение транзакций будет происходить через какой то внутренний API банка
    """
    repo: TransactionRepository

    @override
    async def get_transactions_for_bank_id(self, in_bank_id: str) -> list[Transaction]:
        return await self.repo.get_by_user_bank_id(in_bank_id)
