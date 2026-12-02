from __future__ import annotations

import uuid

from geo_news.ingestion.adapters.base import detect_language, select_adapter
from geo_news.nlp.gazetteer import district_for_place, in_hk


class FakeSource:
    def __init__(self, acquisition: str) -> None:
        self.id = uuid.uuid4()
        self.acquisition = acquisition


def test_detect_language() -> None:
    assert detect_language("深水埗區多條道路水浸") == "zh_hant"
    assert detect_language("Central flooding closes shops") == "en"


def test_select_adapter_prefers_structured_sources() -> None:
    adapters = {name: object() for name in ("rss", "api", "open_news", "web")}
    assert select_adapter(FakeSource("rss"), adapters) is adapters["rss"]  # type: ignore[arg-type]
    assert select_adapter(FakeSource("api"), adapters) is adapters["api"]  # type: ignore[arg-type]
    assert select_adapter(FakeSource("web"), adapters) is adapters["web"]  # type: ignore[arg-type]


def test_gazetteer_helpers() -> None:
    district = district_for_place("Flooding in Sham Shui Po")
    assert district is not None and district.code == "HK-SS"
    assert district_for_place("London") is None
    assert in_hk(22.28, 114.15)
    assert not in_hk(40.7, -74.0)
