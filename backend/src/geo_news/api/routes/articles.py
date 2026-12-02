"""District article endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.session import get_session
from geo_news.domain.schemas import ArticlePage
from geo_news.services.articles import list_district_articles
from geo_news.services.districts import get_district

router = APIRouter(tags=["Map"])


@router.get("/districts/{code}/articles", response_model=ArticlePage)
async def district_articles(
    code: str,
    from_: datetime | None = Query(default=None, alias="from"),
    to: datetime | None = Query(default=None),
    source_ids: list[UUID] | None = Query(default=None),
    topics: list[str] | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
) -> ArticlePage:
    district = await get_district(session, code)
    if district is None:
        raise HTTPException(status_code=404, detail="District not found")
    return await list_district_articles(
        session,
        code,
        from_dt=from_,
        to_dt=to,
        source_ids=source_ids,
        topics=topics,
        limit=limit,
        offset=offset,
    )
