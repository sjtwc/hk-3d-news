"""Pydantic request/response schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from geo_news.domain.enums import (
    IngestionStatus,
    LanguageCode,
    ReportReason,
    ReportStatus,
    SourceAcquisition,
)


class HealthStatus(BaseModel):
    status: str
    checks: dict[str, bool]


class LatLng(BaseModel):
    lat: float
    lon: float


class District(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    code: str
    name_en: str
    name_zh_hant: str
    aliases: list[str] = Field(default_factory=list)
    centroid: LatLng
    population: int | None = None
    geometry: dict[str, object] | None = None


class DistrictCollection(BaseModel):
    districts: list[District]
    total: int


class Marker(BaseModel):
    district_id: UUID
    district_code: str
    name_en: str
    name_zh_hant: str
    centroid: LatLng
    article_count: int
    latest_published_at: datetime
    dominant_topic: str | None = None
    height_weight: float = 0.0


class MarkerList(BaseModel):
    items: list[Marker]
    total: int
    last_updated: datetime
    applied_filters: dict[str, object] = Field(default_factory=dict)


class ArticleSource(BaseModel):
    id: UUID
    name: str


class Article(BaseModel):
    id: UUID
    title: str
    url: str
    source: ArticleSource
    published_at: datetime
    language: LanguageCode
    topic: str


class Pagination(BaseModel):
    limit: int
    offset: int
    total: int


class ArticlePage(BaseModel):
    items: list[Article]
    pagination: Pagination


class Source(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    domains: list[str]
    acquisition: SourceAcquisition
    feed_url: str | None = None
    api_provider: str | None = None
    topic: str
    refresh_interval_minutes: int
    active: bool
    consecutive_failures: int = 0
    last_success_at: datetime | None = None
    last_error: str | None = None


class SourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    domains: list[str] = Field(min_length=1)
    acquisition: SourceAcquisition = SourceAcquisition.OPEN_NEWS
    feed_url: str | None = None
    api_provider: str | None = None
    topic: str = Field(min_length=1)
    refresh_interval_minutes: int = Field(default=15, ge=5, le=1440)
    active: bool = True


class SourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    domains: list[str] | None = Field(default=None, min_length=1)
    acquisition: SourceAcquisition | None = None
    feed_url: str | None = None
    api_provider: str | None = None
    topic: str | None = Field(default=None, min_length=1)
    refresh_interval_minutes: int | None = Field(default=None, ge=5, le=1440)
    active: bool | None = None


class SourceStatus(BaseModel):
    source: Source
    recent_runs: list["IngestionRun"]


class IngestionRun(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    source_id: UUID
    status: IngestionStatus
    trigger: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    articles_found: int = 0
    articles_new: int = 0
    duplicates_removed: int = 0
    mentions_found: int = 0
    mentions_resolved: int = 0
    errors: list[dict[str, object]] = Field(default_factory=list)
    created_at: datetime


class IngestionRunPage(BaseModel):
    items: list[IngestionRun]
    pagination: Pagination


class IngestionTrigger(BaseModel):
    source_ids: list[UUID] = Field(min_length=1, max_length=50)


class ReportCreate(BaseModel):
    district_code: str = Field(pattern=r"^HK-[A-Z]{2}$")
    article_id: UUID | None = None
    reason: ReportReason
    note: str | None = Field(default=None, max_length=1000)


class Report(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    district_code: str | None = None
    article_id: UUID | None = None
    reason: ReportReason
    note: str | None = None
    status: ReportStatus
    created_at: datetime


class SourceOption(BaseModel):
    id: UUID
    name: str


class MarkerEncoding(BaseModel):
    height: str = "article_count"
    color: str = "dominant_topic"


class Meta(BaseModel):
    last_updated: datetime
    sources: list[SourceOption]
    topics: list[str]
    marker_encoding: MarkerEncoding = Field(default_factory=MarkerEncoding)


class Problem(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    instance: str | None = None


SourceStatus.model_rebuild()
