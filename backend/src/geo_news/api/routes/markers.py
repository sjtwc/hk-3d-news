"""Marker endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.session import get_session
from geo_news.domain.schemas import MarkerList
from geo_news.services.markers import list_markers

router = APIRouter(tags=["Map"])


@router.get("/markers", response_model=MarkerList)
async def get_markers(
    from_: datetime | None = Query(default=None, alias="from"),
    to: datetime | None = Query(default=None),
    source_ids: list[UUID] | None = Query(default=None),
    topics: list[str] | None = Query(default=None),
    district_codes: list[str] | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> MarkerList:
    return await list_markers(
        session,
        from_dt=from_,
        to_dt=to,
        source_ids=source_ids,
        topics=topics,
        district_codes=district_codes,
    )
