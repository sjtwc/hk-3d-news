"""District endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.session import get_session
from geo_news.domain.schemas import District, DistrictCollection
from geo_news.services import districts as service

router = APIRouter(tags=["Map"])


@router.get("/districts", response_model=DistrictCollection)
async def list_districts(
    include_geometry: bool = False,
    q: str | None = Query(default=None, max_length=80),
    session: AsyncSession = Depends(get_session),
) -> DistrictCollection:
    items = await service.list_districts(session, include_geometry=include_geometry, q=q)
    return DistrictCollection(districts=items, total=len(items))


@router.get("/districts/{code}", response_model=District)
async def get_district(code: str, session: AsyncSession = Depends(get_session)) -> District:
    item = await service.get_district(session, code)
    if item is None:
        raise HTTPException(status_code=404, detail="District not found")
    return item
