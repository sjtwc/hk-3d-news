"""News source adapter contract."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from geo_news.db.models import NewsSource


@dataclass
class RawArticle:
    title: str
    url: str
    body: str
    published_at: datetime | None
    language: str
    source_name: str = ""


class NewsSourceAdapter(Protocol):
    """A pluggable acquisition strategy for one source."""

    async def fetch(self, source: NewsSource, limit: int = 20) -> list[RawArticle]:
        """Return new raw articles for the source."""


def detect_language(text: str) -> str:
    """Return zh_hant when CJK characters dominate, otherwise en."""

    cjk = sum(1 for char in text if "\u4e00" <= char <= "\u9fff")
    return "zh_hant" if cjk >= max(3, len(text) // 20) else "en"


def select_adapter(source: NewsSource, adapters: dict[str, NewsSourceAdapter]) -> NewsSourceAdapter:
    """Enforce RSS/API preference before the web fallback."""

    if source.acquisition == "rss":
        return adapters["rss"]
    if source.acquisition == "api":
        return adapters.get("api", adapters["open_news"])
    if source.acquisition == "open_news":
        return adapters["open_news"]
    return adapters["web"]
