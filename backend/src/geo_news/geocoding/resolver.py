"""Tiered location resolution."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from geo_news.geocoding import cache
from geo_news.geocoding.google import GeocodeResult, GoogleGeocoder
from geo_news.geocoding.nominatim import NominatimGeocoder
from geo_news.geocoding.raccoon import RaccoonResolver
from geo_news.geocoding.spatial import assign_district
from geo_news.nlp.extractor import MentionCandidate
from geo_news.nlp.gazetteer import BY_CODE


@dataclass(frozen=True)
class ResolverResult:
    district_code: str
    lat: float
    lon: float
    method: str
    confidence: float


class GeocodingResolver:
    """Gazetteer → Google → Nominatim → RACCOON with HK-only acceptance."""

    def __init__(
        self,
        google: GoogleGeocoder | None = None,
        nominatim: NominatimGeocoder | None = None,
        raccoon: RaccoonResolver | None = None,
    ) -> None:
        self.google = google or GoogleGeocoder()
        self.nominatim = nominatim or NominatimGeocoder()
        self.raccoon = raccoon or RaccoonResolver()

    async def resolve(
        self, session: AsyncSession, candidate: MentionCandidate, article_text: str
    ) -> ResolverResult | None:
        if candidate.district_code:
            district = BY_CODE.get(candidate.district_code)
            if district:
                await cache.store(
                    session,
                    candidate.surface,
                    GeocodeResult(
                        lat=district.lat,
                        lon=district.lon,
                        method="gazetteer",
                        confidence=candidate.confidence,
                        formatted_address=f"{district.name_en}, Hong Kong",
                    ),
                )
                return ResolverResult(
                    district_code=district.code,
                    lat=district.lat,
                    lon=district.lon,
                    method="gazetteer",
                    confidence=candidate.confidence,
                )

        if candidate.confidence >= 0.5:
            return None

        tiers: list[tuple[str, GeocodeResult | None]] = []
        cached = await cache.lookup(session, candidate.surface, "google")
        if cached:
            tiers.append(("google", cached))
        else:
            tiers.append(("google", await self.google.geocode(candidate.surface)))

        if not any(result for _, result in tiers):
            cached = await cache.lookup(session, candidate.surface, "nominatim")
            tiers.append(("nominatim", cached or await self.nominatim.geocode(candidate.surface)))

        if not any(result for _, result in tiers):
            tiers.append(("raccoon", await self.raccoon.resolve(candidate.surface, article_text)))

        for method, result in tiers:
            if result is None:
                continue
            district_code = await assign_district(session, result.lat, result.lon)
            if district_code is None:
                continue
            await cache.store(session, candidate.surface, result)
            return ResolverResult(
                district_code=district_code,
                lat=result.lat,
                lon=result.lon,
                method=result.method or method,
                confidence=result.confidence,
            )
        return None
