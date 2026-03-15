"""add chats messages and public keys

Revision ID: 1a2b3c4d5e6f
Revises: 8f3c2d1e9a4b
Create Date: 2026-03-15 14:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1a2b3c4d5e6f"
down_revision: str | Sequence[str] | None = "8f3c2d1e9a4b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


chat_status = sa.Enum("OPEN", "BLOCKED", name="chat_status", create_type=False)


def upgrade() -> None:
    op.add_column("users", sa.Column("public_key", sa.String(), nullable=True))
    op.execute("UPDATE users SET public_key = 'legacy-public-key' WHERE public_key IS NULL")
    op.alter_column("users", "public_key", nullable=False)

    op.create_table(
        "chats",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("first_user_id", sa.UUID(), nullable=False),
        sa.Column("second_user_id", sa.UUID(), nullable=False),
        sa.Column("status", chat_status, nullable=False),
        sa.Column("blocked_by_user_id", sa.UUID(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["first_user_id"], ["users.id"], name=op.f("fk_chats_first_user_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["second_user_id"], ["users.id"], name=op.f("fk_chats_second_user_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["blocked_by_user_id"], ["users.id"], name=op.f("fk_chats_blocked_by_user_id_users"), ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_chats")),
        sa.UniqueConstraint("first_user_id", "second_user_id", name="uq_chats_first_user_id"),
    )
    op.create_index(op.f("ix_chats_first_user_id"), "chats", ["first_user_id"], unique=False)
    op.create_index(op.f("ix_chats_second_user_id"), "chats", ["second_user_id"], unique=False)

    op.create_table(
        "chat_messages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("chat_id", sa.UUID(), nullable=False),
        sa.Column("sender_user_id", sa.UUID(), nullable=False),
        sa.Column("cipher_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["chat_id"], ["chats.id"], name=op.f("fk_chat_messages_chat_id_chats"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["sender_user_id"], ["users.id"], name=op.f("fk_chat_messages_sender_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_chat_messages")),
    )
    op.create_index(op.f("ix_chat_messages_chat_id"), "chat_messages", ["chat_id"], unique=False)
    op.create_index(op.f("ix_chat_messages_created_at"), "chat_messages", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_chat_messages_created_at"), table_name="chat_messages")
    op.drop_index(op.f("ix_chat_messages_chat_id"), table_name="chat_messages")
    op.drop_table("chat_messages")

    op.drop_index(op.f("ix_chats_second_user_id"), table_name="chats")
    op.drop_index(op.f("ix_chats_first_user_id"), table_name="chats")
    op.drop_table("chats")

    op.drop_column("users", "public_key")
    chat_status.drop(op.get_bind(), checkfirst=True)
