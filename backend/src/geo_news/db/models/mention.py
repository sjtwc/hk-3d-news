"""Geographic mentions extracted from articles."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from geo_news.db.base import Base, TimestampMixin


class LocationMention(TimestampMixin, Base):
    __tablename__ = "location_mentions"
    __table_args__ = (
        CheckConstraint("char_start < char_end", name="ck_mentions_span"),
        CheckConstraint("confidence BETWEEN 0 AND 1", name="ck_mentions_confidence"),
        CheckConstraint("status IN ('pending','resolved','rejected','failed')", name="ck_mentions_status"),
        CheckConstraint("retry_count BETWEEN 0 AND 3", name="ck_mentions_retry"),
        CheckConstraint(
            "(status <> 'resolved') OR (district_id IS NOT NULL AND geocode_method IS NOT NULL)",
            name="ck_mentions_resolved_requires_district",
        ),
        UniqueConstraint(
            "article_id",
            "district_id",
            name="uq_mentions_article_district",
        ),
        Index("ix_mentions_article", "article_id"),
        Index("ix_mentions_district", "district_id"),
        Index("ix_mentions_status", "status"),
        Index(
            "ix_mentions_pending",
            "status",
            postgresql_where="status = 'pending'",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    article_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), nullable=False)
    surface_text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False)
    char_start: Mapped[int] = mapped_column(Integer, nullable=False)
    char_end: Mapped[int] = mapped_column(Integer, nullable=False)
    mention_kind: Mapped[str] = mapped_column(String(20), nullable=False, default="district")
    confidence: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    district_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("districts.id", ondelete="SET NULL"))
    geocode_method: Mapped[str | None] = mapped_column(String(20))
    geocode_cache_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("geocode_cache.id", ondelete="SET NULL"))
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(Text)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
