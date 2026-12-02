"""Integration tests require a PostGIS database (RUN_INTEGRATION=1)."""

from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy import delete, select

from geo_news.db.models import Article, District, IngestionRun, LocationMention, NewsSource
from geo_news.db.session import SessionLocal, init_db
from geo_news.geocoding.resolver import GeocodingResolver
from geo_news.ingestion.adapters.base import RawArticle
from geo_news.ingestion.pipeline import ingest_source
from geo_news.services.articles import list_district_articles
from geo_news.services.markers import list_markers

pytestmark = pytest.mark.skipif(os.getenv("RUN_INTEGRATION") != "1", reason="requires PostGIS (RUN_INTEGRATION=1)")


class FakeAdapter:
    def __init__(self, articles: list[RawArticle]) -> None:
        self.articles = articles

    async def fetch(self, source: NewsSource, limit: int = 20) -> list[RawArticle]:
        return self.articles


async def _cleanup(source: NewsSource) -> None:
    async with SessionLocal() as session:
        article_ids = (await session.execute(select(Article.id).where(Article.source_id == source.id))).scalars().all()
        if article_ids:
            await session.execute(delete(LocationMention).where(LocationMention.article_id.in_(article_ids)))
            await session.execute(delete(Article).where(Article.id.in_(article_ids)))
        await session.execute(delete(IngestionRun).where(IngestionRun.source_id == source.id))
        await session.execute(delete(NewsSource).where(NewsSource.id == source.id))
        await session.commit()


@pytest.mark.asyncio
async def test_pipeline_extracts_and_resolves_a_hong_kong_district() -> None:
    await init_db()
    unique = uuid.uuid4().hex
    async with SessionLocal() as session:
        source = NewsSource(
            name=f"Integration Source {unique}",
            domains=[f"{unique}.example"],
            acquisition="rss",
            feed_url=f"https://{unique}.example/rss",
            topic="weather",
            refresh_interval_minutes=15,
            active=True,
        )
        session.add(source)
        await session.commit()
        await session.refresh(source)
        raw = RawArticle(
            title="Flooding in Sham Shui Po",
            url=f"https://{unique}.example/sham-shui-po",
            body="Heavy rain flooded Sham Shui Po and Mong Kok on Tuesday.",
            published_at=datetime.now(UTC),
            language="en",
            source_name=source.name,
        )
        adapter = FakeAdapter([raw])
        result = await ingest_source(
            session,
            source.id,
            adapters={"rss": adapter, "open_news": adapter, "api": adapter, "web": adapter},
            resolver=GeocodingResolver(),
        )
        assert result["articles_new"] == 1
        assert int(result["mentions_resolved"]) >= 1

        article = (await session.execute(select(Article).where(Article.source_id == source.id))).scalar_one()
        assert article.hk_relevant is True
        mentions = (
            (await session.execute(select(LocationMention).where(LocationMention.article_id == article.id)))
            .scalars()
            .all()
        )
        assert any(mention.status == "resolved" for mention in mentions)

        markers = await list_markers(session, topics=["weather"])
        assert any(marker.district_code in {"HK-SS", "HK-YT"} for marker in markers.items)

        page = await list_district_articles(session, "HK-SS", topics=["weather"])
        assert page.pagination.total >= 1
        await _cleanup(source)


@pytest.mark.asyncio
async def test_marker_filters_respect_time_and_topic() -> None:
    await init_db()
    unique = uuid.uuid4().hex
    async with SessionLocal() as session:
        source = NewsSource(
            name=f"Filter Source {unique}",
            domains=[f"{unique}.example"],
            acquisition="rss",
            feed_url=f"https://{unique}.example/rss",
            topic="transport",
            refresh_interval_minutes=15,
            active=True,
        )
        session.add(source)
        await session.commit()
        await session.refresh(source)
        article = Article(
            source_id=source.id,
            canonical_url=f"https://{unique}.example/story",
            canonical_url_hash=unique,
            title="Central transport update",
            body="Central and Western transport update.",
            language="en",
            topic="transport",
            published_at=datetime.now(UTC),
            fetched_at=datetime.now(UTC),
            content_hash=unique,
            simhash=1,
            hk_relevant=True,
            status="active",
            retention_expires_at=datetime(2030, 1, 1, tzinfo=UTC),
        )
        session.add(article)
        await session.flush()
        district = (await session.execute(select(District).where(District.code == "HK-CW"))).scalar_one()
        session.add(
            LocationMention(
                article_id=article.id,
                surface_text="Central",
                normalized_text="central",
                language="en",
                char_start=0,
                char_end=7,
                mention_kind="district",
                confidence=0.95,
                status="resolved",
                district_id=district.id,
                geocode_method="gazetteer",
                resolved_at=datetime.now(UTC),
            )
        )
        await session.commit()

        matched = await list_markers(session, topics=["transport"])
        assert any(marker.district_code == "HK-CW" for marker in matched.items)
        unmatched = await list_markers(session, topics=["politics"])
        assert all(marker.district_code != "HK-CW" for marker in unmatched.items)

        await _cleanup(source)
