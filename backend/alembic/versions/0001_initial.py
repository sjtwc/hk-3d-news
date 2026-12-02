"""Initial schema.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-03
"""

from collections.abc import Sequence

from sqlalchemy import text

from alembic import op
from geo_news.db import models  # noqa: F401
from geo_news.db.base import Base

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    bind.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    bind.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
    bind.execute(text("CREATE EXTENSION IF NOT EXISTS pgcrypto"))
    Base.metadata.create_all(bind=bind)
    bind.execute(
        text(
            """
            CREATE MATERIALIZED VIEW IF NOT EXISTS district_markers AS
            SELECT d.id AS district_id,
                   count(DISTINCT a.id) AS article_count,
                   max(a.published_at) AS latest_published_at,
                   mode() WITHIN GROUP (ORDER BY a.topic) AS dominant_topic,
                   now() AS refreshed_at
            FROM districts d
            JOIN location_mentions m ON m.district_id = d.id AND m.status = 'resolved'
            JOIN articles a ON a.id = m.article_id
            WHERE a.status = 'active' AND a.duplicate_of_id IS NULL AND a.hk_relevant
              AND a.retention_expires_at > now()
            GROUP BY d.id
            """
        )
    )
    bind.execute(
        text("CREATE UNIQUE INDEX IF NOT EXISTS ux_district_markers_district ON district_markers (district_id)")
    )


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(text("DROP MATERIALIZED VIEW IF EXISTS district_markers"))
    Base.metadata.drop_all(bind=bind)
