"""Add transactions table

Revision ID: bc1f648106a0
Revises: b9331cebe513
Create Date: 2026-03-14 08:11:18.547423

"""

import csv
import datetime
from collections.abc import Sequence
from pathlib import Path

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bc1f648106a0"
down_revision: str | Sequence[str] | None = "b9331cebe513"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Path to the CSV fixture, relative to the backend root
_CSV_PATH = Path(__file__).parent.parent.parent.parent.parent.parent.parent / "transaction.csv"
_BATCH_SIZE = 10_000
_NOW = datetime.datetime.now(datetime.UTC)


def upgrade() -> None:
    transactions_table = op.create_table(
        "transactions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_bank_id", sa.String(), nullable=False),
        sa.Column("date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("merchant_type_code", sa.String(), nullable=False),
        sa.Column("merchant_name", sa.String(), nullable=False),
        sa.Column("category_name", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_transactions")),
    )
    op.create_index(op.f("ix_transactions_user_bank_id"), "transactions", ["user_bank_id"], unique=False)

    # --- Data fixture: load transaction.csv ---
    batch: list[dict] = []
    conn = op.get_bind()

    with _CSV_PATH.open(mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            date_str = row["real_transaction_dttm"]
            try:
                date_val = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").replace(
                    tzinfo=datetime.UTC
                )
            except ValueError:
                date_val = _NOW

            batch.append(
                {
                    "id": row["transaction_rk"],
                    "user_bank_id": row["party_rk"],
                    "date": date_val,
                    "merchant_type_code": row["merchant_type_code"],
                    "merchant_name": row["merchant_nm"],
                    "category_name": row["category_nm"],
                    "created_at": _NOW,
                    "updated_at": _NOW,
                }
            )

            if len(batch) >= _BATCH_SIZE:
                conn.execute(transactions_table.insert(), batch)
                batch = []

    if batch:
        conn.execute(transactions_table.insert(), batch)


def downgrade() -> None:
    op.drop_index(op.f("ix_transactions_user_bank_id"), table_name="transactions")
    op.drop_table("transactions")
