"""Administrative source endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.core.security import require_admin
from geo_news.db.session import get_session
from geo_news.domain.schemas import Source, SourceCreate, SourceStatus, SourceUpdate
from geo_news.services import ingestion as ingestion_service
from geo_news.services import sources as service

router = APIRouter(tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/sources", response_model=list[Source])
async def list_sources(active: bool | None = None, session: AsyncSession = Depends(get_session)) -> list[Source]:
    return await service.list_sources(session, active=active)


@router.post("/sources", response_model=Source, status_code=status.HTTP_201_CREATED)
async def create_source(payload: SourceCreate, session: AsyncSession = Depends(get_session)) -> Source:
    try:
        return await service.create_source(session, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/sources/{source_id}", response_model=Source)
async def update_source(
    source_id: UUID,
    payload: SourceUpdate,
    session: AsyncSession = Depends(get_session),
) -> Source:
    try:
        source = await service.update_source(session, source_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if source is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.delete("/sources/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: UUID, session: AsyncSession = Depends(get_session)) -> Response:
    if not await service.delete_source(session, source_id):
        raise HTTPException(status_code=404, detail="Source not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/sources/{source_id}/status", response_model=SourceStatus)
async def get_source_status(source_id: UUID, session: AsyncSession = Depends(get_session)) -> SourceStatus:
    status_payload = await ingestion_service.source_status(session, source_id)
    if status_payload is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return status_payload
