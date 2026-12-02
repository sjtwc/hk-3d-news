"""Web-page fallback acquisition, optionally rendered with Playwright."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from geo_news.db.models import NewsSource
from geo_news.ingestion.adapters.base import RawArticle, detect_language
from geo_news.ingestion.adapters.rss import RssAdapter


class PlaywrightAdapter:
    """Last-resort HTML acquisition for sources without a feed or API."""

    def __init__(self) -> None:
        self._rss = RssAdapter()

    async def _render(self, url: str) -> str:
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch()
                page = await browser.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                content = await page.content()
                await browser.close()
                return str(content)
        except Exception:
            return ""

    async def fetch(self, source: NewsSource, limit: int = 20) -> list[RawArticle]:
        if source.feed_url:
            return await self._rss.fetch(source, limit)
        domain = source.domains[0] if source.domains else ""
        if not domain:
            return []
        root = f"https://{domain}"
        html = await self._render(root)
        if not html:
            try:
                async with httpx.AsyncClient(headers={"User-Agent": "hk-3d-news/1.0 (news map)"}) as client:
                    response = await client.get(root, timeout=20, follow_redirects=True)
                    response.raise_for_status()
                    html = response.text
            except Exception:
                return []
        soup = BeautifulSoup(html, "html.parser")
        links: list[str] = []
        for anchor in soup.find_all("a", href=True):
            href_value = anchor.get("href")
            if not isinstance(href_value, str):
                continue
            href = urljoin(root, href_value)
            if urlsplit(href).netloc != urlsplit(root).netloc:
                continue
            if re.search(r"/(news|article|story|post)/", href) and href not in links:
                links.append(href)
            if len(links) >= limit:
                break
        articles: list[RawArticle] = []
        async with httpx.AsyncClient(headers={"User-Agent": "hk-3d-news/1.0 (news map)"}) as client:
            for url in links:
                try:
                    response = await client.get(url, timeout=15, follow_redirects=True)
                    page = BeautifulSoup(response.text, "html.parser")
                    title = page.title.get_text(strip=True) if page.title else url
                    body = " ".join(paragraph.get_text(" ", strip=True) for paragraph in page.find_all("p"))
                    if not body:
                        continue
                    articles.append(
                        RawArticle(
                            title=title,
                            url=url,
                            body=body,
                            published_at=datetime.now(UTC),
                            language=detect_language(f"{title} {body}"),
                            source_name=source.name,
                        )
                    )
                except Exception:
                    continue
        return articles
