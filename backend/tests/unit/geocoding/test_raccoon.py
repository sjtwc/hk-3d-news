from __future__ import annotations

import pytest

from geo_news.core.config import get_settings
from geo_news.geocoding.raccoon import RaccoonResolver
from geo_news.geocoding.spatial import _nearest_fallback


def test_raccoon_candidates_and_resolution() -> None:
    resolver = RaccoonResolver()
    assert resolver._candidates("Central")
    assert resolver._candidates("zzzz") == []


@pytest.mark.asyncio
async def test_raccoon_returns_a_hong_kong_candidate() -> None:
    resolver = RaccoonResolver()
    previous = get_settings().llm_api_key
    get_settings().llm_api_key = None
    try:
        result = await resolver.resolve("Mong Kok", "Mong Kok story")
        assert result is not None
        assert result.method == "raccoon"
        assert result.confidence == 0.55
    finally:
        get_settings().llm_api_key = previous


@pytest.mark.asyncio
async def test_raccoon_returns_none_without_candidates() -> None:
    resolver = RaccoonResolver()
    assert await resolver.resolve("zzzz", "nothing") is None


def test_nearest_fallback_is_bounded() -> None:
    assert _nearest_fallback(22.286, 114.15) == "HK-CW"
    assert _nearest_fallback(51.5, -0.12) is None
