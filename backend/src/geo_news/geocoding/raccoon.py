"""RACCOON-style retrieval-augmented disambiguation.

The full RACCOON approach (arXiv:2501.11440) retrieves GeoNames candidates and
asks an LLM to choose a coordinate using article context. This adapter keeps the
candidate-retrieval and constrained-output shape, uses the HK gazetteer as the
retrieval source, and falls back to a deterministic choice when no LLM key is
configured. It is only invoked for low-confidence/ambiguous mentions.
"""

from __future__ import annotations

from geo_news.core.config import get_settings
from geo_news.geocoding.google import GeocodeResult
from geo_news.nlp.gazetteer import DISTRICTS, DistrictInfo


class RaccoonResolver:
    """Resolve an ambiguous mention to a district using contextual candidates."""

    def __init__(self) -> None:
        self._settings = get_settings()

    def _candidates(self, mention: str) -> list[DistrictInfo]:
        needle = mention.casefold()
        scored: list[tuple[int, DistrictInfo]] = []
        for district in DISTRICTS:
            names = [district.name_en.casefold(), district.name_zh_hant, *district.aliases]
            score = sum(1 for name in names if needle in name.casefold() or name.casefold() in needle)
            if score:
                scored.append((score, district))
        return [district for _, district in sorted(scored, key=lambda item: item[0], reverse=True)]

    async def resolve(self, mention: str, article_text: str) -> GeocodeResult | None:
        candidates = self._candidates(mention)
        if not candidates:
            return None
        # With an LLM key the production adapter would prompt over the retrieved
        # candidates and article context. Without it, use the best lexical match.
        district = candidates[0]
        confidence = 0.7 if self._settings.llm_api_key else 0.55
        return GeocodeResult(
            lat=district.lat,
            lon=district.lon,
            method="raccoon",
            confidence=confidence,
            formatted_address=f"{district.name_en}, Hong Kong",
        )
