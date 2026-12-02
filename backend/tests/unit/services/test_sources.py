from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from geo_news.db.models import NewsSource
from geo_news.domain.enums import SourceAcquisition
from geo_news.domain.schemas import SourceCreate, SourceUpdate
from geo_news.services.sources import _validate


def _source() -> NewsSource:
    return NewsSource(
        id=uuid.uuid4(),
        name="Existing",
        domains=["example.hk"],
        acquisition="rss",
        feed_url="https://example.hk/rss",
        topic="general",
        refresh_interval_minutes=15,
        active=True,
        consecutive_failures=0,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )


def test_rss_requires_a_feed_url() -> None:
    with pytest.raises(ValueError, match="feed_url"):
        _validate(SourceCreate(name="x", domains=["x.hk"], acquisition=SourceAcquisition.RSS, topic="t"))


def test_api_requires_a_provider() -> None:
    with pytest.raises(ValueError, match="api_provider"):
        _validate(SourceCreate(name="x", domains=["x.hk"], acquisition=SourceAcquisition.API, topic="t"))


def test_update_validation_uses_existing_values() -> None:
    _validate(SourceUpdate(topic="weather"), _source())
    current = _source()
    current.feed_url = None
    with pytest.raises(ValueError, match="feed_url"):
        _validate(SourceUpdate(acquisition=SourceAcquisition.RSS), current)


def test_valid_source_passes() -> None:
    _validate(
        SourceCreate(
            name="x",
            domains=["x.hk"],
            acquisition=SourceAcquisition.RSS,
            feed_url="https://x.hk/rss",
            topic="t",
        )
    )
