"""User-submitted district corrections."""

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from geo_news.db.base import Base, TimestampMixin


class DistrictReport(TimestampMixin, Base):
    __tablename__ = "district_reports"
    __table_args__ = (
        CheckConstraint(
            "reason IN ('wrong_district','not_a_place','out_of_scope','other')",
            name="ck_district_reports_reason",
        ),
        CheckConstraint(
            "status IN ('open','reviewed','resolved','dismissed')",
            name="ck_district_reports_status",
        ),
        Index("ix_district_reports_status_created", "status", "created_at"),
        Index("ix_district_reports_district", "district_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    district_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("districts.id", ondelete="RESTRICT"), nullable=False)
    article_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("articles.id", ondelete="SET NULL"))
    reason: Mapped[str] = mapped_column(String(30), nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")
