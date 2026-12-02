"""Seed the 18 Hong Kong districts from the local GeoJSON file."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from geoalchemy2 import Geography
from sqlalchemy import cast, func, select

from geo_news.db.models import District
from geo_news.db.session import SessionLocal, dispose_db, init_db

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "hk_districts.geojson"


async def seed() -> int:
    await init_db()
    payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    async with SessionLocal() as session:
        for feature in payload["features"]:
            props = feature["properties"]
            lon, lat = props["centroid"]
            geom_expr = func.ST_Multi(func.ST_SetSRID(func.ST_GeomFromGeoJSON(json.dumps(feature["geometry"])), 4326))
            centroid_expr = cast(func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326), Geography)
            existing = (
                await session.execute(select(District).where(District.code == props["code"]))
            ).scalar_one_or_none()
            if existing:
                existing.name_en = props["name_en"]
                existing.name_zh_hant = props["name_zh_hant"]
                existing.aliases = props["aliases"]
                existing.geom = geom_expr
                existing.centroid = centroid_expr
            else:
                session.add(
                    District(
                        code=props["code"],
                        name_en=props["name_en"],
                        name_zh_hant=props["name_zh_hant"],
                        aliases=props["aliases"],
                        geom=geom_expr,
                        centroid=centroid_expr,
                        population=props.get("population"),
                    )
                )
        await session.commit()
    await dispose_db()
    return len(payload["features"])


if __name__ == "__main__":
    count = asyncio.run(seed())
    print(f"Seeded {count} districts")
