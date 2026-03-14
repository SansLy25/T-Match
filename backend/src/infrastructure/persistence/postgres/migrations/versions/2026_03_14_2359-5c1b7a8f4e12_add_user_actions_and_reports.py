"""add_user_actions_and_reports

Revision ID: 5c1b7a8f4e12
Revises: e1234780a514
Create Date: 2026-03-14 23:59:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "5c1b7a8f4e12"
down_revision: str | Sequence[str] | None = "e1234780a514"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


user_action_type = sa.Enum("LIKE", "DISLIKE", "BLOCK", name="user_action_type", create_type=False)
report_reason = sa.Enum(
    "SPAM",
    "INAPPROPRIATE_CONTENT",
    "HARASSMENT",
    "FAKE_PROFILE",
    "OTHER",
    name="report_reason",
    create_type=False,
)


def upgrade() -> None:
    op.create_table(
        "user_actions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("actor_user_id", sa.UUID(), nullable=False),
        sa.Column("target_user_id", sa.UUID(), nullable=False),
        sa.Column("action_type", user_action_type, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("actor_user_id <> target_user_id", name="actor_not_target"),
        sa.ForeignKeyConstraint(
            ["actor_user_id"], ["users.id"], name=op.f("fk_user_actions_actor_user_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["target_user_id"], ["users.id"], name=op.f("fk_user_actions_target_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_actions")),
        sa.UniqueConstraint("actor_user_id", "target_user_id", name="uq_user_actions_actor_target"),
    )
    op.create_index(op.f("ix_user_actions_actor_user_id"), "user_actions", ["actor_user_id"], unique=False)
    op.create_index(op.f("ix_user_actions_target_user_id"), "user_actions", ["target_user_id"], unique=False)

    op.create_table(
        "user_reports",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("reporter_user_id", sa.UUID(), nullable=False),
        sa.Column("target_user_id", sa.UUID(), nullable=False),
        sa.Column("reason", report_reason, nullable=False),
        sa.Column("comment", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("reporter_user_id <> target_user_id", name="reporter_not_target"),
        sa.ForeignKeyConstraint(
            ["reporter_user_id"], ["users.id"], name=op.f("fk_user_reports_reporter_user_id_users"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["target_user_id"], ["users.id"], name=op.f("fk_user_reports_target_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_reports")),
    )
    op.create_index(op.f("ix_user_reports_reporter_user_id"), "user_reports", ["reporter_user_id"], unique=False)
    op.create_index(op.f("ix_user_reports_target_user_id"), "user_reports", ["target_user_id"], unique=False)
    op.create_index(op.f("ix_user_reports_created_at"), "user_reports", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_user_reports_created_at"), table_name="user_reports")
    op.drop_index(op.f("ix_user_reports_target_user_id"), table_name="user_reports")
    op.drop_index(op.f("ix_user_reports_reporter_user_id"), table_name="user_reports")
    op.drop_table("user_reports")

    op.drop_index(op.f("ix_user_actions_target_user_id"), table_name="user_actions")
    op.drop_index(op.f("ix_user_actions_actor_user_id"), table_name="user_actions")
    op.drop_table("user_actions")

    report_reason.drop(op.get_bind(), checkfirst=True)
    user_action_type.drop(op.get_bind(), checkfirst=True)
