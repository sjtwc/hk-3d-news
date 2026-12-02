"""Google Geocoding API client."""

from __future__ import annotations

from dataclasses import dataclass

import httpx

from geo_news.core.config import get_settings
from geo_news.nlp.gazetteer import in_hk


@dataclass(frozen=True)
class GeocodeResult:
    lat: float
    lon: float
    method: str
    confidence: float
    formatted_address: str | None = None


class GoogleGeocoder:
    """Resolve a place name inside Hong Kong using the Geocoding API."""

    endpoint = "https://maps.googleapis.com/maps/api/geocode/json"

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client
        self._settings = get_settings()

    async def geocode(self, query: str) -> GeocodeResult | None:
        if not self._settings.google_maps_api_key:
            return None
        params = {
            "address": f"{query}, Hong Kong",
            "region": "hk",
            "components": "country:HK",
            "key": self._settings.google_maps_api_key,
        }
        client = self._client or httpx.AsyncClient()
        try:
            response = await client.get(self.endpoint, params=params, timeout=15)
            response.raise_for_status()
            payload = response.json()
        except Exception:
            return None
        finally:
            if self._client is None:
                await client.aclose()
        results = payload.get("results") or []
        if not results:
            return None
        location = results[0]["geometry"]["location"]
        lat, lon = float(location["lat"]), float(location["lng"])
        if not in_hk(lat, lon):
            return None
        return GeocodeResult(
            lat=lat,
            lon=lon,
            method="google",
            confidence=0.9,
            formatted_address=results[0].get("formatted_address"),
        )
