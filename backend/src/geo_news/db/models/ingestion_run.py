"""Ingestion run history."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from geo_news.db.base import Base, TimestampMixin


class IngestionRun(TimestampMixin, Base):
    __tablename__ = "ingestion_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('queued','running','succeeded','partial','failed')",
            name="ck_ingestion_runs_status",
        ),
        CheckConstraint("trigger IN ('schedule','manual','retry')", name="ck_ingestion_runs_trigger"),
        CheckConstraint(
            "articles_found >= 0 AND articles_new >= 0 AND duplicates_removed >= 0 "
            "AND mentions_found >= 0 AND mentions_resolved >= 0",
            name="ck_ingestion_runs_counts",
        ),
        Index("ix_ingestion_runs_source_started", "source_id", "started_at"),
        Index("ix_ingestion_runs_started", "started_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("news_sources.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="queued")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    articles_found: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    articles_new: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duplicates_removed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mentions_found: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mentions_resolved: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    errors: Mapped[list[dict[str, object]]] = mapped_column(JSONB, nullable=False, default=list, server_default="[]")
    trigger: Mapped[str] = mapped_column(String(20), nullable=False, default="schedule")
