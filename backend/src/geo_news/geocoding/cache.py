"""Geocode cache helpers with provider-specific TTLs."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.core.config import get_settings
from geo_news.db.models import GeocodeCache
from geo_news.geocoding.google import GeocodeResult


def query_hash(query: str, method: str) -> str:
    normalized = " ".join(query.casefold().split())
    return hashlib.sha256(f"{method}:{normalized}".encode()).hexdigest()


async def lookup(session: AsyncSession, query: str, method: str) -> GeocodeResult | None:
    try:
        row = (
            await session.execute(select(GeocodeCache).where(GeocodeCache.query_hash == query_hash(query, method)))
        ).scalar_one_or_none()
    except Exception:
        return None
    if row is None or row.expires_at <= datetime.now(UTC) or row.latitude is None:
        return None
    row.hit_count += 1
    await session.flush()
    return GeocodeResult(
        lat=float(row.latitude),
        lon=float(row.longitude or 0),
        method=method,
        confidence=0.8,
        formatted_address=row.formatted_address,
    )


async def store(session: AsyncSession, query: str, result: GeocodeResult) -> None:
    settings = get_settings()
    now = datetime.now(UTC)
    ttl_days = settings.google_cache_days if result.method == "google" else 365
    digest = query_hash(query, result.method)
    try:
        existing = (
            await session.execute(select(GeocodeCache).where(GeocodeCache.query_hash == digest))
        ).scalar_one_or_none()
        if existing is not None:
            existing.hit_count += 1
            await session.flush()
            return
        async with session.begin_nested():
            session.add(
                GeocodeCache(
                    query_hash=digest,
                    normalized_query=query,
                    method=result.method,
                    latitude=result.lat,
                    longitude=result.lon,
                    formatted_address=result.formatted_address,
                    fetched_at=now,
                    expires_at=now + timedelta(days=ttl_days),
                )
            )
            await session.flush()
    except Exception:
        # A cache write must never invalidate the surrounding ingestion transaction.
        return
