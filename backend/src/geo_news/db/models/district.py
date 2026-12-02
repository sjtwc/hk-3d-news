"""Hong Kong district entities."""

import uuid
from typing import Any

from geoalchemy2 import Geography, Geometry
from sqlalchemy import Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from geo_news.db.base import Base, TimestampMixin


class District(TimestampMixin, Base):
    __tablename__ = "districts"
    __table_args__ = (
        UniqueConstraint("code", name="uq_districts_code"),
        Index("ix_districts_geom", "geom", postgresql_using="gist"),
        Index("ix_districts_centroid", "centroid", postgresql_using="gist"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(8), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    name_zh_hant: Mapped[str] = mapped_column(String(120), nullable=False)
    aliases: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, server_default="{}")
    geom: Mapped[Any] = mapped_column(Geometry("MULTIPOLYGON", srid=4326), nullable=False)
    centroid: Mapped[Any] = mapped_column(Geography("POINT", srid=4326), nullable=False)
    population: Mapped[int | None] = mapped_column(Integer)
