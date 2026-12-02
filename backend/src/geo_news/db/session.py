"""Async database engine, sessions, and schema bootstrap."""

from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from geo_news.core.config import get_settings
from geo_news.db import models  # noqa: F401  (register models with metadata)
from geo_news.db.base import Base

settings = get_settings()
engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=settings.environment != "test",
    poolclass=NullPool if settings.environment == "test" else None,
    future=True,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding one session per request."""

    async with SessionLocal() as session:
        yield session


MATERIALIZED_VIEW_SQL = """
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
GROUP BY d.id;
CREATE UNIQUE INDEX IF NOT EXISTS ux_district_markers_district
  ON district_markers (district_id);
"""


async def init_db() -> None:
    """Create extensions, tables, and the marker view for development."""

    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS pgcrypto"))
        await conn.run_sync(Base.metadata.create_all)
        for statement in MATERIALIZED_VIEW_SQL.strip().split(";\n"):
            if statement.strip():
                await conn.execute(text(statement))


async def dispose_db() -> None:
    """Dispose the engine during shutdown."""

    await engine.dispose()
