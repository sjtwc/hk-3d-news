"""District read services."""

import json
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import District
from geo_news.domain.schemas import District as DistrictSchema
from geo_news.domain.schemas import LatLng


def _to_schema(
    district: District,
    lat: float | None,
    lon: float | None,
    geometry: str | None = None,
) -> DistrictSchema:
    return DistrictSchema(
        id=district.id,
        code=district.code,
        name_en=district.name_en,
        name_zh_hant=district.name_zh_hant,
        aliases=district.aliases or [],
        centroid=LatLng(lat=float(lat or 0), lon=float(lon or 0)),
        population=district.population,
        geometry=json.loads(geometry) if geometry else None,
    )


def _base_select(include_geometry: bool) -> Any:
    columns: list[Any] = [
        District,
        func.ST_Y(cast(District.centroid, Geometry)).label("lat"),
        func.ST_X(cast(District.centroid, Geometry)).label("lon"),
    ]
    if include_geometry:
        columns.append(func.ST_AsGeoJSON(District.geom).label("geometry"))
    return select(*columns)


async def list_districts(
    session: AsyncSession, *, include_geometry: bool = False, q: str | None = None
) -> list[DistrictSchema]:
    stmt = _base_select(include_geometry).order_by(District.code)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                District.name_en.ilike(pattern),
                District.name_zh_hant.ilike(pattern),
                func.array_to_string(District.aliases, ",").ilike(pattern),
            )
        )
    rows = (await session.execute(stmt)).all()
    return [
        _to_schema(
            row[0],
            row.lat,
            row.lon,
            row.geometry if include_geometry else None,
        )
        for row in rows
    ]


async def get_district(session: AsyncSession, code: str, *, include_geometry: bool = False) -> DistrictSchema | None:
    stmt = _base_select(include_geometry).where(District.code == code.upper())
    row = (await session.execute(stmt)).first()
    if row is None:
        return None
    return _to_schema(row[0], row.lat, row.lon, row.geometry if include_geometry else None)


async def search_districts(session: AsyncSession, q: str, limit: int = 8) -> list[DistrictSchema]:
    return (await list_districts(session, q=q))[:limit]
