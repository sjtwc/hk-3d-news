"""Ingestion pipeline orchestration."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.core.config import get_settings
from geo_news.core.logging import get_logger
from geo_news.db.models import Article, District, IngestionRun, LocationMention, NewsSource
from geo_news.db.views import refresh_district_markers
from geo_news.geocoding.resolver import GeocodingResolver
from geo_news.ingestion.adapters.base import RawArticle, select_adapter
from geo_news.ingestion.adapters.open_news import OpenNewsAdapter
from geo_news.ingestion.adapters.playwright import PlaywrightAdapter
from geo_news.ingestion.adapters.rss import RssAdapter
from geo_news.ingestion.dedup import content_hash, simhash, url_hash
from geo_news.ingestion.relevance import is_relevant
from geo_news.nlp.extractor import extract_mentions

logger = get_logger(__name__)


def build_adapters() -> dict[str, Any]:
    return {
        "open_news": OpenNewsAdapter(),
        "api": OpenNewsAdapter(),
        "rss": RssAdapter(),
        "web": PlaywrightAdapter(),
    }


async def _persist_article(
    session: AsyncSession,
    source: NewsSource,
    raw: RawArticle,
    resolver: GeocodingResolver,
) -> tuple[Article, int, int]:
    settings = get_settings()
    now = datetime.now(UTC)
    published_at = raw.published_at or now
    article = Article(
        source_id=source.id,
        canonical_url=raw.url,
        canonical_url_hash=url_hash(raw.url),
        title=raw.title,
        body=raw.body,
        language=raw.language,
        topic=source.topic,
        published_at=published_at,
        published_at_inferred=raw.published_at is None,
        fetched_at=now,
        content_hash=content_hash(raw.title, raw.body),
        simhash=simhash(raw.title, raw.body),
        hk_relevant=True,
        status="active",
        retention_expires_at=published_at + timedelta(days=settings.retention_days),
    )
    session.add(article)
    await session.flush()

    mentions_found = 0
    mentions_resolved = 0
    seen_districts: set[str] = set()
    for candidate in extract_mentions(raw.body or raw.title, raw.language):
        mentions_found += 1
        result = await resolver.resolve(session, candidate, raw.body)
        district_id = None
        if result and result.district_code not in seen_districts:
            district_row = (
                await session.execute(select(District.id).where(District.code == result.district_code))
            ).scalar_one_or_none()
            if district_row:
                district_id = district_row
                seen_districts.add(result.district_code)
                mentions_resolved += 1
        status = "resolved" if district_id else ("failed" if candidate.confidence < 0.5 else "rejected")
        session.add(
            LocationMention(
                article_id=article.id,
                surface_text=candidate.surface,
                normalized_text=candidate.normalized,
                language=raw.language,
                char_start=candidate.start,
                char_end=max(candidate.end, candidate.start + 1),
                mention_kind=candidate.kind,
                confidence=Decimal(str(round(candidate.confidence, 3))),
                status=status,
                district_id=district_id,
                geocode_method=result.method if result else None,
                retry_count=0,
                last_error=None if result else "no confident Hong Kong district",
                resolved_at=datetime.now(UTC) if result else None,
            )
        )
    await session.flush()
    return article, mentions_found, mentions_resolved


async def ingest_source(
    session: AsyncSession,
    source_id: UUID | str,
    run_id: UUID | str | None = None,
    *,
    limit: int = 20,
    adapters: dict[str, Any] | None = None,
    resolver: GeocodingResolver | None = None,
) -> dict[str, int | str]:
    """Collect, filter, extract, resolve, and persist one source's articles."""

    source = await session.get(NewsSource, UUID(str(source_id)))
    if source is None:
        raise ValueError("source not found")

    run: IngestionRun | None = None
    if run_id:
        run = await session.get(IngestionRun, UUID(str(run_id)))
    if run is None:
        run = IngestionRun(source_id=source.id, status="running", trigger="schedule")
        session.add(run)
    run.status = "running"
    run.started_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(run)

    resolver = resolver or GeocodingResolver()
    adapters = adapters or build_adapters()
    adapter = select_adapter(source, adapters)
    counts: dict[str, int] = {
        "articles_found": 0,
        "articles_new": 0,
        "duplicates_removed": 0,
        "mentions_found": 0,
        "mentions_resolved": 0,
    }
    errors: list[dict[str, object]] = []

    try:
        raw_articles = await adapter.fetch(source, limit=limit)
        counts["articles_found"] = len(raw_articles)
        for raw in raw_articles:
            existing = (
                await session.execute(select(Article.id).where(Article.canonical_url_hash == url_hash(raw.url)))
            ).scalar_one_or_none()
            if existing:
                counts["duplicates_removed"] += 1
                continue
            if not is_relevant(raw.title, raw.body):
                continue
            article, found, resolved = await _persist_article(session, source, raw, resolver)
            counts["articles_new"] += 1
            counts["mentions_found"] += found
            counts["mentions_resolved"] += resolved
            logger.info(
                "article_ingested",
                article_id=str(article.id),
                source_id=str(source.id),
                mentions_found=found,
                mentions_resolved=resolved,
            )
        run.status = "succeeded" if not errors else "partial"
        run.finished_at = datetime.now(UTC)
        run.articles_found = counts["articles_found"]
        run.articles_new = counts["articles_new"]
        run.duplicates_removed = counts["duplicates_removed"]
        run.mentions_found = counts["mentions_found"]
        run.mentions_resolved = counts["mentions_resolved"]
        run.errors = errors
        source.last_success_at = datetime.now(UTC)
        source.consecutive_failures = 0
        source.last_error = None
        await session.commit()
        await refresh_district_markers(session)
        return {**counts, "status": run.status}
    except Exception as exc:  # noqa: BLE001 - pipeline boundary
        await session.rollback()
        run = await session.get(IngestionRun, run.id)
        source = await session.get(NewsSource, source.id)
        if run:
            run.status = "failed"
            run.finished_at = datetime.now(UTC)
            run.errors = [{"stage": "pipeline", "message": str(exc)}]
        if source:
            source.consecutive_failures += 1
            source.last_error = str(exc)[:2000]
            source.last_error_at = datetime.now(UTC)
            if source.consecutive_failures >= 2:
                source.active = False
        await session.commit()
        logger.error("ingestion_failed", source_id=str(source_id), error=str(exc))
        return {**counts, "status": "failed", "error": str(exc)}
