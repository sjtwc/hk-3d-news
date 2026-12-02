"""Correction report service."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import District, DistrictReport
from geo_news.domain.schemas import Report, ReportCreate


async def create_report(
    session: AsyncSession, payload: ReportCreate, district_code: str | None = None
) -> Report | None:
    code = (payload.district_code or district_code or "").upper()
    district = (await session.execute(select(District).where(District.code == code))).scalar_one_or_none()
    if district is None:
        return None
    report = DistrictReport(
        district_id=district.id,
        article_id=payload.article_id,
        reason=payload.reason.value,
        note=payload.note,
    )
    session.add(report)
    await session.commit()
    await session.refresh(report)
    return Report(
        id=report.id,
        district_code=district.code,
        article_id=report.article_id,
        reason=payload.reason,
        note=report.note,
        status=report.status,
        created_at=report.created_at,
    )
