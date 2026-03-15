import asyncio
import csv
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import override

from src.application.interfaces.transaction_provider import TransactionProvider
from src.domain.user.entities.transaction import Transaction


@dataclass
class CsvTransactionProvider(TransactionProvider):
    csv_path: Path
    _cache: dict[str, list[Transaction]] = field(default_factory=dict)

    @override
    async def get_transactions_for_bank_id(self, in_bank_id: str) -> list[Transaction]:
        if in_bank_id in self._cache:
            return self._cache[in_bank_id]

        transactions = await asyncio.to_thread(self._load_transactions, in_bank_id)
        self._cache[in_bank_id] = transactions
        return transactions

    def _load_transactions(self, in_bank_id: str) -> list[Transaction]:
        transactions: list[Transaction] = []

        with self.csv_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                if row["party_rk"] != in_bank_id:
                    continue

                transactions.append(
                    Transaction(
                        id=row["transaction_rk"],
                        user_bank_id=row["party_rk"],
                        date=datetime.fromisoformat(row["real_transaction_dttm"]),
                        merchant_type_code=row["merchant_type_code"],
                        merchant_name=row["merchant_nm"],
                        category_name=row["category_nm"],
                    )
                )

        return transactions
