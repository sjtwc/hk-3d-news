"""Integration tests for admin services (RUN_INTEGRATION=1)."""

from __future__ import annotations

import os
import uuid

import pytest

from geo_news.db.session import SessionLocal, init_db
from geo_news.domain.schemas import SourceCreate, SourceUpdate
from geo_news.services import ingestion as ingestion_service
from geo_news.services import sources as source_service

pytestmark = pytest.mark.skipif(os.getenv("RUN_INTEGRATION") != "1", reason="requires PostGIS (RUN_INTEGRATION=1)")


@pytest.mark.asyncio
async def test_source_crud_and_manual_run() -> None:
    await init_db()
    unique = uuid.uuid4().hex
    async with SessionLocal() as session:
        source = await source_service.create_source(
            session,
            SourceCreate(
                name=f"Admin Source {unique}",
                domains=[f"{unique}.example"],
                acquisition="rss",
                feed_url=f"https://{unique}.example/rss",
                topic="politics",
                refresh_interval_minutes=30,
                active=True,
            ),
        )
        updated = await source_service.update_source(session, source.id, SourceUpdate(refresh_interval_minutes=45))
        assert updated is not None and updated.refresh_interval_minutes == 45

        runs = await ingestion_service.trigger_runs(session, [source.id])
        assert len(runs) == 1 and runs[0].status == "queued"

        status = await ingestion_service.source_status(session, source.id)
        assert status is not None and status.source.id == source.id

        assert await source_service.delete_source(session, source.id) is True
        assert await source_service.get_source(session, source.id) is None


@pytest.mark.asyncio
async def test_duplicate_source_name_is_rejected() -> None:
    await init_db()
    unique = uuid.uuid4().hex
    async with SessionLocal() as session:
        payload = SourceCreate(
            name=f"Duplicate {unique}",
            domains=[f"{unique}.example"],
            acquisition="rss",
            feed_url=f"https://{unique}.example/rss",
            topic="general",
        )
        source = await source_service.create_source(session, payload)
        with pytest.raises(ValueError):
            await source_service.create_source(session, payload)
        await source_service.delete_source(session, source.id)
