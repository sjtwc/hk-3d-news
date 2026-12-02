"""News source configuration."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from geo_news.db.base import Base, TimestampMixin
from geo_news.domain.enums import SourceAcquisition


class NewsSource(TimestampMixin, Base):
    __tablename__ = "news_sources"
    __table_args__ = (
        CheckConstraint(
            "acquisition IN ('open_news','rss','api','web')",
            name="ck_news_sources_acquisition",
        ),
        CheckConstraint(
            "refresh_interval_minutes BETWEEN 5 AND 1440",
            name="ck_news_sources_refresh_interval",
        ),
        CheckConstraint("cardinality(domains) >= 1", name="ck_news_sources_domains"),
        CheckConstraint(
            "(acquisition <> 'rss') OR (feed_url IS NOT NULL)",
            name="ck_news_sources_rss_feed",
        ),
        CheckConstraint(
            "(acquisition <> 'api') OR (api_provider IS NOT NULL)",
            name="ck_news_sources_api_provider",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    domains: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, default=list)
    acquisition: Mapped[str] = mapped_column(String(20), nullable=False, default=SourceAcquisition.OPEN_NEWS.value)
    feed_url: Mapped[str | None] = mapped_column(String(1000))
    api_provider: Mapped[str | None] = mapped_column(String(200))
    topic: Mapped[str] = mapped_column(String(120), nullable=False)
    refresh_interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    consecutive_failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[str | None] = mapped_column(String(2000))
    last_error_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
