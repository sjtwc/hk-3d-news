"""Celery job implementations."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import delete, select

from geo_news.db.models import Article, GeocodeCache, IngestionRun, NewsSource
from geo_news.db.session import SessionLocal
from geo_news.db.views import refresh_district_markers
from geo_news.ingestion.pipeline import ingest_source
from geo_news.tasks.celery_app import celery_app


async def _ingest(source_id: str, run_id: str | None) -> dict[str, int | str]:
    async with SessionLocal() as session:
        return await ingest_source(session, UUID(source_id), UUID(run_id) if run_id else None)


@celery_app.task(name="geo_news.ingest_source")
def ingest_source_task(source_id: str, run_id: str | None = None) -> dict[str, int | str]:
    return asyncio.run(_ingest(source_id, run_id))


async def _dispatch_due() -> int:
    async with SessionLocal() as session:
        sources = (await session.execute(select(NewsSource).where(NewsSource.active.is_(True)))).scalars().all()
        now = datetime.now(UTC)
        dispatched = 0
        for source in sources:
            due_at = (source.last_success_at or datetime.min.replace(tzinfo=UTC)) + timedelta(
                minutes=source.refresh_interval_minutes
            )
            if due_at > now:
                continue
            run = IngestionRun(source_id=source.id, status="queued", trigger="schedule")
            session.add(run)
            await session.commit()
            await session.refresh(run)
            ingest_source_task.delay(str(source.id), str(run.id))
            dispatched += 1
        return dispatched


@celery_app.task(name="geo_news.dispatch_due_sources")
def dispatch_due_sources() -> int:
    return asyncio.run(_dispatch_due())


async def _retention_purge() -> int:
    async with SessionLocal() as session:
        result = await session.execute(delete(Article).where(Article.retention_expires_at < datetime.now(UTC)))
        await session.execute(delete(GeocodeCache).where(GeocodeCache.expires_at < datetime.now(UTC)))
        await session.commit()
        return int(getattr(result, "rowcount", 0) or 0)


@celery_app.task(name="geo_news.retention_purge")
def retention_purge() -> int:
    return asyncio.run(_retention_purge())


async def _refresh_markers() -> None:
    async with SessionLocal() as session:
        await refresh_district_markers(session)


@celery_app.task(name="geo_news.refresh_markers")
def refresh_markers() -> None:
    asyncio.run(_refresh_markers())
