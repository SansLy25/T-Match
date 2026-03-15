"""add matches and android push tokens

Revision ID: 8f3c2d1e9a4b
Revises: 5c1b7a8f4e12
Create Date: 2026-03-15 11:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8f3c2d1e9a4b"
down_revision: str | Sequence[str] | None = "5c1b7a8f4e12"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("android_push_token", sa.String(), nullable=True))

    op.create_table(
        "matches",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("first_user_id", sa.UUID(), nullable=False),
        sa.Column("second_user_id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("first_user_id <> second_user_id", name="match_users_are_distinct"),
        sa.ForeignKeyConstraint(
            ["first_user_id"], ["users.id"], name=op.f("fk_matches_first_user_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["second_user_id"], ["users.id"], name=op.f("fk_matches_second_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_matches")),
        sa.UniqueConstraint("first_user_id", "second_user_id", name="uq_matches_first_user_id"),
    )
    op.create_index(op.f("ix_matches_first_user_id"), "matches", ["first_user_id"], unique=False)
    op.create_index(op.f("ix_matches_second_user_id"), "matches", ["second_user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_matches_second_user_id"), table_name="matches")
    op.drop_index(op.f("ix_matches_first_user_id"), table_name="matches")
    op.drop_table("matches")
    op.drop_column("users", "android_push_token")
