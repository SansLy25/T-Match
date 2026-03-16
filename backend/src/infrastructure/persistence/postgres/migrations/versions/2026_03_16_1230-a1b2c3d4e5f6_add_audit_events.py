"""add audit events

Revision ID: a1b2c3d4e5f6
Revises: 2026_03_15_1400-1a2b3c4d5e6f
Create Date: 2026-03-16 12:30:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: str | None = "1a2b3c4d5e6f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


audit_event_type = sa.Enum(
    "LIKE_RECEIVED",
    "MATCH",
    "BLOCK",
    "UNBLOCK",
    "REPORT",
    name="audit_event_type",
    create_type=False,
)


def upgrade() -> None:
    op.create_table(
        "audit_events",
        sa.Column("owner_user_id", sa.UUID(), nullable=False),
        sa.Column("event_type", audit_event_type, nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_audit_events")),
    )
    op.create_index(op.f("ix_audit_events_owner_user_id"), "audit_events", ["owner_user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_audit_events_owner_user_id"), table_name="audit_events")
    op.drop_table("audit_events")
    audit_event_type.drop(op.get_bind(), checkfirst=True)
