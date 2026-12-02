"""News source administration services."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.db.models import NewsSource
from geo_news.domain.enums import SourceAcquisition
from geo_news.domain.schemas import Source, SourceCreate, SourceUpdate


def _to_schema(source: NewsSource) -> Source:
    return Source.model_validate(source)


def _validate(payload: SourceCreate | SourceUpdate, current: NewsSource | None = None) -> None:
    acquisition = payload.acquisition or (current.acquisition if current else None)
    feed_url = payload.feed_url if payload.feed_url is not None else (current.feed_url if current else None)
    api_provider = (
        payload.api_provider if payload.api_provider is not None else (current.api_provider if current else None)
    )
    if acquisition == SourceAcquisition.RSS and not feed_url:
        raise ValueError("feed_url is required when acquisition is 'rss'")
    if acquisition == SourceAcquisition.API and not api_provider:
        raise ValueError("api_provider is required when acquisition is 'api'")
    domains = payload.domains if payload.domains is not None else (current.domains if current else [])
    if not domains:
        raise ValueError("at least one domain is required")


async def list_sources(session: AsyncSession, *, active: bool | None = None) -> list[Source]:
    stmt = select(NewsSource).order_by(NewsSource.name)
    if active is not None:
        stmt = stmt.where(NewsSource.active.is_(active))
    return [_to_schema(source) for source in (await session.execute(stmt)).scalars()]


async def get_source(session: AsyncSession, source_id: UUID) -> Source | None:
    source = await session.get(NewsSource, source_id)
    return _to_schema(source) if source else None


async def create_source(session: AsyncSession, payload: SourceCreate) -> Source:
    _validate(payload)
    source = NewsSource(
        name=payload.name,
        domains=payload.domains,
        acquisition=payload.acquisition.value,
        feed_url=payload.feed_url,
        api_provider=payload.api_provider,
        topic=payload.topic,
        refresh_interval_minutes=payload.refresh_interval_minutes,
        active=payload.active,
    )
    session.add(source)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("a source with this name already exists") from exc
    await session.refresh(source)
    return _to_schema(source)


async def update_source(session: AsyncSession, source_id: UUID, payload: SourceUpdate) -> Source | None:
    source = await session.get(NewsSource, source_id)
    if source is None:
        return None
    _validate(payload, source)
    data = payload.model_dump(exclude_unset=True)
    if "acquisition" in data and data["acquisition"] is not None:
        data["acquisition"] = data["acquisition"].value
    for key, value in data.items():
        setattr(source, key, value)
    await session.commit()
    await session.refresh(source)
    return _to_schema(source)


async def delete_source(session: AsyncSession, source_id: UUID) -> bool:
    source = await session.get(NewsSource, source_id)
    if source is None:
        return False
    await session.delete(source)
    await session.commit()
    return True


async def set_source_failure(session: AsyncSession, source_id: UUID, error: str) -> None:
    source = await session.get(NewsSource, source_id)
    if source is None:
        return
    source.consecutive_failures += 1
    source.last_error = error[:2000]
    if source.consecutive_failures >= 2:
        source.active = False
    await session.commit()
