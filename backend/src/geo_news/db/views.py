"""Materialized-view maintenance helpers."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def refresh_district_markers(session: AsyncSession) -> None:
    """Refresh the marker aggregate view concurrently when possible."""

    try:
        await session.execute(text("REFRESH MATERIALIZED VIEW CONCURRENTLY district_markers"))
    except Exception:
        # The view may not exist yet during first boot or in unit-test environments.
        await session.rollback()
        return
    await session.commit()
