from __future__ import annotations

from typing import Any

import pytest

from geo_news.geocoding.google import GeocodeResult
from geo_news.geocoding.resolver import GeocodingResolver
from geo_news.nlp.extractor import MentionCandidate


class FakeSession:
    def add(self, _obj: Any) -> None:
        return None

    async def flush(self) -> None:
        return None

    async def rollback(self) -> None:
        return None

    async def execute(self, _stmt: Any) -> Any:
        raise RuntimeError("no database in unit tests")


class FakeGoogle:
    def __init__(self, result: GeocodeResult | None) -> None:
        self.result = result

    async def geocode(self, _query: str) -> GeocodeResult | None:
        return self.result


class FakeRaccoon:
    async def resolve(self, _mention: str, _text: str) -> GeocodeResult | None:
        return None


@pytest.mark.asyncio
async def test_gazetteer_tier_returns_district_centroid() -> None:
    resolver = GeocodingResolver(google=FakeGoogle(None), raccoon=FakeRaccoon())
    candidate = MentionCandidate(
        surface="Central",
        normalized="central",
        start=0,
        end=7,
        kind="district",
        confidence=0.95,
        district_code="HK-CW",
    )
    result = await resolver.resolve(FakeSession(), candidate, "Central flooding")
    assert result is not None
    assert result.district_code == "HK-CW"
    assert result.method == "gazetteer"


@pytest.mark.asyncio
async def test_out_of_hong_kong_google_result_is_rejected() -> None:
    resolver = GeocodingResolver(
        google=FakeGoogle(GeocodeResult(lat=51.5, lon=-0.12, method="google", confidence=0.9)),
        raccoon=FakeRaccoon(),
    )
    candidate = MentionCandidate(
        surface="Springfield",
        normalized="springfield",
        start=0,
        end=10,
        kind="ambiguous",
        confidence=0.3,
        district_code=None,
    )
    assert await resolver.resolve(FakeSession(), candidate, "Springfield news") is None


@pytest.mark.asyncio
async def test_hong_kong_google_result_maps_to_nearest_district() -> None:
    resolver = GeocodingResolver(
        google=FakeGoogle(GeocodeResult(lat=22.286, lon=114.15, method="google", confidence=0.9)),
        raccoon=FakeRaccoon(),
    )
    candidate = MentionCandidate(
        surface="Central",
        normalized="central",
        start=0,
        end=7,
        kind="ambiguous",
        confidence=0.3,
        district_code=None,
    )
    result = await resolver.resolve(FakeSession(), candidate, "Central news")
    assert result is not None
    assert result.district_code == "HK-CW"
