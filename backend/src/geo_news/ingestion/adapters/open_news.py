"""Open News API acquisition with an RSS fallback."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from geo_news.db.models import NewsSource
from geo_news.ingestion.adapters.base import RawArticle, detect_language
from geo_news.ingestion.adapters.rss import RssAdapter


class OpenNewsAdapter:
    """Use the `open-news-api` package when installed; otherwise fall back to RSS."""

    def __init__(self) -> None:
        self._rss = RssAdapter()

    async def fetch(self, source: NewsSource, limit: int = 20) -> list[RawArticle]:
        try:
            import open_news  # type: ignore[import-not-found,unused-ignore]

            results = await asyncio.to_thread(
                open_news.search,
                source.name,
                country="hk",
                max_results=limit,
            )
            articles: list[RawArticle] = []
            for item in results or []:
                title = str(item.get("title", "")).strip()
                url = str(item.get("url", "")).strip()
                if not title or not url:
                    continue
                body = str(item.get("text") or item.get("summary") or "")
                articles.append(
                    RawArticle(
                        title=title,
                        url=url,
                        body=body,
                        published_at=item.get("published_at") or datetime.now(UTC),
                        language=detect_language(f"{title} {body}"),
                        source_name=source.name,
                    )
                )
            if articles:
                return articles
        except Exception:
            pass
        return await self._rss.fetch(source, limit)
