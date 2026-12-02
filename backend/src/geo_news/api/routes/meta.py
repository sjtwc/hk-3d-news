"""Map metadata and filter options."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import Article, NewsSource
from geo_news.db.session import get_session
from geo_news.domain.schemas import MarkerEncoding, Meta, SourceOption

router = APIRouter(tags=["Map"])


@router.get("/meta", response_model=Meta)
async def get_meta(session: AsyncSession = Depends(get_session)) -> Meta:
    last_updated = (await session.execute(select(func.max(Article.fetched_at)))).scalar_one() or datetime.now(UTC)
    sources = (
        await session.execute(
            select(NewsSource.id, NewsSource.name).where(NewsSource.active.is_(True)).order_by(NewsSource.name)
        )
    ).all()
    topics = [row[0] for row in (await session.execute(select(Article.topic).distinct().order_by(Article.topic))).all()]
    return Meta(
        last_updated=last_updated,
        sources=[SourceOption(id=row.id, name=row.name) for row in sources],
        topics=topics,
        marker_encoding=MarkerEncoding(),
    )
