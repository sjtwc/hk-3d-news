"""Article read services."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import Article, District, LocationMention, NewsSource
from geo_news.domain.schemas import Article as ArticleSchema
from geo_news.domain.schemas import ArticlePage, ArticleSource, Pagination


async def list_district_articles(
    session: AsyncSession,
    district_code: str,
    *,
    from_dt: datetime | None = None,
    to_dt: datetime | None = None,
    source_ids: list[UUID] | None = None,
    topics: list[str] | None = None,
    limit: int = 20,
    offset: int = 0,
) -> ArticlePage:
    conditions = [
        District.code == district_code.upper(),
        LocationMention.status == "resolved",
        Article.status == "active",
        Article.duplicate_of_id.is_(None),
        Article.hk_relevant.is_(True),
        Article.retention_expires_at > func.now(),
    ]
    if from_dt:
        conditions.append(Article.published_at >= from_dt)
    if to_dt:
        conditions.append(Article.published_at < to_dt)
    if source_ids:
        conditions.append(Article.source_id.in_(source_ids))
    if topics:
        conditions.append(Article.topic.in_(topics))
    base = (
        select(Article, NewsSource.name, District.code)
        .join(LocationMention, LocationMention.article_id == Article.id)
        .join(District, District.id == LocationMention.district_id)
        .join(NewsSource, NewsSource.id == Article.source_id)
        .where(and_(*conditions))
    )
    count_stmt = (
        select(func.count(func.distinct(Article.id)))
        .join(LocationMention, LocationMention.article_id == Article.id)
        .join(District, District.id == LocationMention.district_id)
        .where(and_(*conditions))
    )
    total = int((await session.execute(count_stmt)).scalar_one())
    rows = (
        await session.execute(
            base.order_by(Article.published_at.desc().nullslast(), Article.id.desc()).limit(limit).offset(offset)
        )
    ).all()
    items = [
        ArticleSchema(
            id=article.id,
            title=article.title,
            url=article.canonical_url,
            source=ArticleSource(id=article.source_id, name=source_name),
            published_at=article.published_at or article.fetched_at,
            language=article.language,
            topic=article.topic,
        )
        for article, source_name, _code in rows
    ]
    return ArticlePage(items=items, pagination=Pagination(limit=limit, offset=offset, total=total))
