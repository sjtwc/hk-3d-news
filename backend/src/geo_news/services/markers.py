"""Marker aggregation over resolved mentions."""

import math
from datetime import UTC, datetime
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import and_, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import Article, District, LocationMention
from geo_news.domain.schemas import LatLng, Marker, MarkerList


def _filters(
    *,
    from_dt: datetime | None,
    to_dt: datetime | None,
    source_ids: list[Any] | None,
    topics: list[str] | None,
    district_codes: list[str] | None,
) -> list[Any]:
    conditions: list[Any] = [
        Article.status == "active",
        Article.duplicate_of_id.is_(None),
        Article.hk_relevant.is_(True),
        Article.retention_expires_at > func.now(),
        LocationMention.status == "resolved",
    ]
    if from_dt:
        conditions.append(Article.published_at >= from_dt)
    if to_dt:
        conditions.append(Article.published_at < to_dt)
    if source_ids:
        conditions.append(Article.source_id.in_(source_ids))
    if topics:
        conditions.append(Article.topic.in_(topics))
    if district_codes:
        conditions.append(District.code.in_(district_codes))
    return conditions


async def list_markers(
    session: AsyncSession,
    *,
    from_dt: datetime | None = None,
    to_dt: datetime | None = None,
    source_ids: list[Any] | None = None,
    topics: list[str] | None = None,
    district_codes: list[str] | None = None,
) -> MarkerList:
    conditions = _filters(
        from_dt=from_dt,
        to_dt=to_dt,
        source_ids=source_ids,
        topics=topics,
        district_codes=district_codes,
    )
    stmt = (
        select(
            District.id,
            District.code,
            District.name_en,
            District.name_zh_hant,
            func.ST_Y(cast(District.centroid, Geometry)).label("lat"),
            func.ST_X(cast(District.centroid, Geometry)).label("lon"),
            func.count(func.distinct(Article.id)).label("article_count"),
            func.max(Article.published_at).label("latest_published_at"),
            func.mode().within_group(Article.topic).label("dominant_topic"),
        )
        .join(LocationMention, LocationMention.district_id == District.id)
        .join(Article, Article.id == LocationMention.article_id)
        .where(and_(*conditions))
        .group_by(
            District.id,
            District.code,
            District.name_en,
            District.name_zh_hant,
            District.centroid,
        )
        .order_by(func.count(func.distinct(Article.id)).desc())
    )
    rows = (await session.execute(stmt)).all()
    max_count = max((row.article_count for row in rows), default=0)
    items = [
        Marker(
            district_id=row.id,
            district_code=row.code,
            name_en=row.name_en,
            name_zh_hant=row.name_zh_hant,
            centroid=LatLng(lat=float(row.lat), lon=float(row.lon)),
            article_count=row.article_count,
            latest_published_at=row.latest_published_at or datetime.now(UTC),
            dominant_topic=row.dominant_topic,
            height_weight=(max(0.15, math.log1p(row.article_count) / math.log1p(max_count)) if max_count else 0.0),
        )
        for row in rows
    ]
    last_updated = max((item.latest_published_at for item in items), default=datetime.now(UTC))
    return MarkerList(
        items=items,
        total=len(items),
        last_updated=last_updated,
        applied_filters={
            "from": from_dt.isoformat() if from_dt else None,
            "to": to_dt.isoformat() if to_dt else None,
            "source_ids": [str(value) for value in source_ids or []],
            "topics": topics or [],
            "district_codes": district_codes or [],
        },
    )
