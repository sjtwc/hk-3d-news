"""Public correction report endpoint."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.api.rate_limit import rate_limit
from geo_news.core.config import get_settings
from geo_news.db.session import get_session
from geo_news.domain.schemas import Report, ReportCreate
from geo_news.services.reports import create_report

router = APIRouter(tags=["Reports"])
settings = get_settings()


@router.post("/reports", response_model=Report, status_code=status.HTTP_201_CREATED)
async def submit_report(
    payload: ReportCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    _: None = Depends(rate_limit(settings.rate_limit_reports_per_minute)),
) -> Report:
    report = await create_report(session, payload)
    if report is None:
        raise HTTPException(status_code=404, detail="District not found")
    return report
