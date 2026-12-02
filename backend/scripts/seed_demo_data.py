"""Seed a demo source and deterministic articles for local validation."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select

from geo_news.db.models import Article, District, LocationMention, NewsSource
from geo_news.db.session import SessionLocal, dispose_db, init_db
from geo_news.db.views import refresh_district_markers
from geo_news.ingestion.dedup import content_hash, simhash, url_hash

DEMO_ARTICLES = [
    {
        "title": "Central and Western district hit by flooding after storm",
        "body": "Heavy rain flooded Sheung Wan and Central on Tuesday, forcing shops to close.",
        "language": "en",
        "topic": "weather",
        "district": "HK-CW",
        "url": "https://demo.hknews.example/central-flooding",
    },
    {
        "title": "深水埗暴雨後交通混亂",
        "body": "深水埗區多條道路水浸，市民出行受阻，運輸署呼籲改道。",
        "language": "zh_hant",
        "topic": "transport",
        "district": "HK-SS",
        "url": "https://demo.hknews.example/sham-shui-po-rain",
    },
    {
        "title": "Tsim Sha Tsui sees record visitors",
        "body": "Mong Kok and Tsim Sha Tsui businesses reported strong weekend footfall and sales.",
        "language": "en",
        "topic": "business",
        "district": "HK-YT",
        "url": "https://demo.hknews.example/tsim-sha-tsui-visitors",
    },
]


async def seed() -> int:
    await init_db()
    async with SessionLocal() as session:
        source = (
            await session.execute(select(NewsSource).where(NewsSource.name == "Demo HK News"))
        ).scalar_one_or_none()
        if source is None:
            source = NewsSource(
                name="Demo HK News",
                domains=["demo.hknews.example"],
                acquisition="rss",
                feed_url="https://demo.hknews.example/rss",
                topic="general",
                refresh_interval_minutes=15,
                active=True,
            )
            session.add(source)
            await session.commit()
            await session.refresh(source)
        now = datetime.now(UTC)
        created = 0
        for index, item in enumerate(DEMO_ARTICLES):
            if (
                await session.execute(select(Article.id).where(Article.canonical_url_hash == url_hash(item["url"])))
            ).scalar_one_or_none():
                continue
            published = now - timedelta(hours=index + 1)
            article = Article(
                source_id=source.id,
                canonical_url=item["url"],
                canonical_url_hash=url_hash(item["url"]),
                title=item["title"],
                body=item["body"],
                language=item["language"],
                topic=item["topic"],
                published_at=published,
                fetched_at=now,
                content_hash=content_hash(item["title"], item["body"]),
                simhash=simhash(item["title"], item["body"]),
                hk_relevant=True,
                status="active",
                retention_expires_at=published + timedelta(days=90),
            )
            session.add(article)
            await session.flush()
            district_id = (
                await session.execute(select(District.id).where(District.code == item["district"]))
            ).scalar_one_or_none()
            if district_id:
                session.add(
                    LocationMention(
                        article_id=article.id,
                        surface_text=item["title"].split()[0],
                        normalized_text=item["title"].lower(),
                        language=item["language"],
                        char_start=0,
                        char_end=max(1, len(item["title"].split()[0])),
                        mention_kind="district",
                        confidence=Decimal("0.950"),
                        status="resolved",
                        district_id=district_id,
                        geocode_method="gazetteer",
                        resolved_at=now,
                    )
                )
            created += 1
        await session.commit()
        await refresh_district_markers(session)
    await dispose_db()
    return created


if __name__ == "__main__":
    count = asyncio.run(seed())
    print(f"Seeded {count} demo articles")
