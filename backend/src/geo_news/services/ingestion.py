"""Ingestion run listing and triggering."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import IngestionRun, NewsSource
from geo_news.domain.schemas import (
    IngestionRun as IngestionRunSchema,
)
from geo_news.domain.schemas import (
    IngestionRunPage,
    Pagination,
    SourceStatus,
)
from geo_news.services.sources import get_source


async def list_runs(
    session: AsyncSession,
    *,
    source_id: UUID | None = None,
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> IngestionRunPage:
    conditions = []
    if source_id:
        conditions.append(IngestionRun.source_id == source_id)
    if status:
        conditions.append(IngestionRun.status == status)
    stmt = select(IngestionRun).where(*conditions).order_by(IngestionRun.created_at.desc())
    total = int((await session.execute(select(func.count()).select_from(IngestionRun).where(*conditions))).scalar_one())
    rows = (await session.execute(stmt.limit(limit).offset(offset))).scalars().all()
    return IngestionRunPage(
        items=[IngestionRunSchema.model_validate(row) for row in rows],
        pagination=Pagination(limit=limit, offset=offset, total=total),
    )


async def trigger_runs(session: AsyncSession, source_ids: list[UUID]) -> list[IngestionRunSchema]:
    sources = (await session.execute(select(NewsSource).where(NewsSource.id.in_(source_ids)))).scalars().all()
    runs: list[IngestionRun] = []
    for source in sources:
        run = IngestionRun(
            source_id=source.id,
            status="queued",
            trigger="manual",
            started_at=None,
        )
        session.add(run)
        runs.append(run)
    await session.commit()
    for run in runs:
        await session.refresh(run)
    try:
        from geo_news.tasks.celery_app import celery_app

        for run in runs:
            celery_app.send_task("geo_news.ingest_source", args=[str(run.source_id), str(run.id)])
    except Exception:
        # The API remains usable without a broker; the run stays queued for a worker.
        pass
    return [IngestionRunSchema.model_validate(run) for run in runs]


async def source_status(session: AsyncSession, source_id: UUID) -> SourceStatus | None:
    source = await get_source(session, source_id)
    if source is None:
        return None
    page = await list_runs(session, source_id=source_id, limit=5)
    return SourceStatus(source=source, recent_runs=page.items)


async def mark_run_started(session: AsyncSession, run_id: UUID) -> None:
    run = await session.get(IngestionRun, run_id)
    if run:
        run.status = "running"
        run.started_at = datetime.now(UTC)
        await session.commit()
