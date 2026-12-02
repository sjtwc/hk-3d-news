"""Add filter indexes for the map query paths.

Revision ID: 0011_filter_indexes
Revises: 0001_initial
Create Date: 2026-12-03
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0011_filter_indexes"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "ix_articles_published_active",
        "articles",
        ["published_at"],
        postgresql_where="status = 'active'",
        if_not_exists=True,
    )
    op.create_index(
        "ix_articles_source_published_desc",
        "articles",
        ["source_id", "published_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_articles_topic_published_desc",
        "articles",
        ["topic", "published_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_mentions_pending_status",
        "location_mentions",
        ["status"],
        postgresql_where="status = 'pending'",
        if_not_exists=True,
    )


def downgrade() -> None:
    op.drop_index("ix_mentions_pending_status", table_name="location_mentions")
    op.drop_index("ix_articles_topic_published_desc", table_name="articles")
    op.drop_index("ix_articles_source_published_desc", table_name="articles")
    op.drop_index("ix_articles_published_active", table_name="articles")
