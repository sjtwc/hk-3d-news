"""Administrative ingestion endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.core.security import require_admin
from geo_news.db.session import get_session
from geo_news.domain.schemas import IngestionRun, IngestionRunPage, IngestionTrigger
from geo_news.services import ingestion as service

router = APIRouter(tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/ingestion/runs", response_model=IngestionRunPage)
async def list_runs(
    source_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
) -> IngestionRunPage:
    return await service.list_runs(
        session,
        source_id=source_id,
        status=status_filter,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/ingestion/runs",
    response_model=list[IngestionRun],
    status_code=status.HTTP_202_ACCEPTED,
)
async def trigger_runs(payload: IngestionTrigger, session: AsyncSession = Depends(get_session)) -> list[IngestionRun]:
    runs = await service.trigger_runs(session, payload.source_ids)
    if not runs:
        raise HTTPException(status_code=404, detail="No matching sources found")
    return runs
