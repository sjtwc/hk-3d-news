"""PostGIS point-in-polygon district assignment with a nearest fallback."""

from __future__ import annotations

import math

from geoalchemy2 import Geometry
from sqlalchemy import cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import District
from geo_news.nlp.gazetteer import DISTRICTS, in_hk

MAX_NEAREST_DEGREES = 0.08  # roughly 8-9 km; accepts harbour/edge points only


def _nearest_fallback(lat: float, lon: float) -> str | None:
    best: tuple[float, str] | None = None
    for district in DISTRICTS:
        distance = math.hypot(lat - district.lat, lon - district.lon)
        if best is None or distance < best[0]:
            best = (distance, district.code)
    if best and best[0] <= MAX_NEAREST_DEGREES:
        return best[1]
    return None


async def assign_district(session: AsyncSession, lat: float, lon: float) -> str | None:
    """Return the district containing the point, or a bounded nearest district."""

    if not in_hk(lat, lon):
        return None
    point = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
    try:
        code = (
            await session.execute(select(District.code).where(func.ST_Contains(District.geom, point)).limit(1))
        ).scalar_one_or_none()
        if code:
            return str(code)
        nearest = (
            await session.execute(
                select(
                    District.code,
                    func.ST_Distance(cast(District.centroid, Geometry), point),
                )
                .order_by(func.ST_Distance(cast(District.centroid, Geometry), point))
                .limit(1)
            )
        ).first()
        if nearest and float(nearest[1]) <= MAX_NEAREST_DEGREES:
            return str(nearest[0])
    except Exception:
        # Unit-test / no-database fallback.
        return _nearest_fallback(lat, lon)
    return _nearest_fallback(lat, lon)
