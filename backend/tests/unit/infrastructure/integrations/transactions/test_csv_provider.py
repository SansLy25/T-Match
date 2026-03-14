import pytest

from src.infrastructure.integrations.transactions.csv_provider import CsvTransactionProvider

pytestmark = pytest.mark.asyncio


async def test_reads_transactions_by_in_bank_id(tmp_path) -> None:
    csv_path = tmp_path / "transaction.csv"
    csv_path.write_text(
        "\n".join(
            [
                "real_transaction_dttm,party_rk,transaction_rk,merchant_type_code,merchant_nm,category_nm",
                "2025-02-05 19:35:31,user-1,tx-1,5411,Store 1,Food",
                "2025-02-05 19:35:32,user-2,tx-2,5814,Cafe 1,Cafe",
                "2025-02-05 19:35:33,user-1,tx-3,4131,Taxi 1,Transport",
            ]
        ),
        encoding="utf-8",
    )

    provider = CsvTransactionProvider(csv_path=csv_path)

    transactions = await provider.get_transactions_for_bank_id("user-1")

    assert [transaction.id for transaction in transactions] == ["tx-1", "tx-3"]
    assert all(transaction.user_bank_id == "user-1" for transaction in transactions)
