"""RSS and feed-based acquisition."""

from __future__ import annotations

import re
from datetime import UTC, datetime

import feedparser
import httpx
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

from geo_news.db.models import NewsSource
from geo_news.ingestion.adapters.base import RawArticle, detect_language


def _strip_html(html: str) -> str:
    try:
        return str(BeautifulSoup(html, "html.parser").get_text(" ", strip=True))
    except Exception:
        return re.sub(r"<[^>]+>", " ", html)


async def _fetch_page_text(client: httpx.AsyncClient, url: str) -> str:
    try:
        response = await client.get(url, timeout=15, follow_redirects=True)
        response.raise_for_status()
        return _strip_html(response.text)
    except Exception:
        return ""


class RssAdapter:
    """Fetch entries from a configured RSS/Atom feed."""

    async def fetch(self, source: NewsSource, limit: int = 20) -> list[RawArticle]:
        if not source.feed_url:
            return []
        async with httpx.AsyncClient(headers={"User-Agent": "hk-3d-news/1.0 (news map)"}) as client:
            response = await client.get(source.feed_url, timeout=20, follow_redirects=True)
            response.raise_for_status()
            parsed = feedparser.parse(response.content)
            articles: list[RawArticle] = []
            for entry in parsed.entries[:limit]:
                title = str(entry.get("title", "")).strip()
                link = str(entry.get("link", "")).strip()
                if not title or not link:
                    continue
                summary = _strip_html(str(entry.get("summary", "")))
                body = await _fetch_page_text(client, link) or summary
                published_at = None
                if entry.get("published"):
                    try:
                        published_at = date_parser.parse(entry.published).astimezone(UTC)
                    except (TypeError, ValueError):
                        published_at = None
                text = f"{title} {body}"
                articles.append(
                    RawArticle(
                        title=title,
                        url=link,
                        body=body,
                        published_at=published_at or datetime.now(UTC),
                        language=detect_language(text),
                        source_name=source.name,
                    )
                )
            return articles
