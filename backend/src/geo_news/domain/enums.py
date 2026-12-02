"""Shared enumerations used by models, schemas, and services."""

from enum import StrEnum


class SourceAcquisition(StrEnum):
    OPEN_NEWS = "open_news"
    RSS = "rss"
    API = "api"
    WEB = "web"


class LanguageCode(StrEnum):
    EN = "en"
    ZH_HANT = "zh_hant"


class ArticleStatus(StrEnum):
    ACTIVE = "active"
    STALE = "stale"
    REMOVED = "removed"


class MentionStatus(StrEnum):
    PENDING = "pending"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    FAILED = "failed"


class GeocodeMethod(StrEnum):
    GAZETTEER = "gazetteer"
    GOOGLE = "google"
    NOMINATIM = "nominatim"
    RACCOON = "raccoon"


class IngestionStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    PARTIAL = "partial"
    FAILED = "failed"


class IngestionTrigger(StrEnum):
    SCHEDULE = "schedule"
    MANUAL = "manual"
    RETRY = "retry"


class ReportStatus(StrEnum):
    OPEN = "open"
    REVIEWED = "reviewed"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class ReportReason(StrEnum):
    WRONG_DISTRICT = "wrong_district"
    NOT_A_PLACE = "not_a_place"
    OUT_OF_SCOPE = "out_of_scope"
    OTHER = "other"
