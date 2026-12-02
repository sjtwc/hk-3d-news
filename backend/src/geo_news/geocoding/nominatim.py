"""Nominatim fallback client respecting the public usage policy."""

from __future__ import annotations

import asyncio
import time

import httpx

from geo_news.core.config import get_settings
from geo_news.geocoding.google import GeocodeResult
from geo_news.nlp.gazetteer import in_hk


class NominatimGeocoder:
    """Cache-first, one-request-per-second Nominatim client."""

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client
        self._settings = get_settings()
        self._lock = asyncio.Lock()
        self._last_call = 0.0

    async def _throttle(self) -> None:
        async with self._lock:
            elapsed = time.monotonic() - self._last_call
            wait = self._settings.nominatim_min_interval_seconds - elapsed
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_call = time.monotonic()

    async def geocode(self, query: str) -> GeocodeResult | None:
        await self._throttle()
        params: dict[str, str | int] = {
            "q": f"{query}, Hong Kong",
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "hk",
            "addressdetails": 1,
        }
        client = self._client or httpx.AsyncClient()
        try:
            response = await client.get(
                f"{self._settings.nominatim_base_url.rstrip('/')}/search",
                params=params,
                headers={"User-Agent": self._settings.nominatim_user_agent},
                timeout=20,
            )
            response.raise_for_status()
            results = response.json()
        except Exception:
            return None
        finally:
            if self._client is None:
                await client.aclose()
        if not results:
            return None
        lat, lon = float(results[0]["lat"]), float(results[0]["lon"])
        if not in_hk(lat, lon):
            return None
        return GeocodeResult(
            lat=lat,
            lon=lon,
            method="nominatim",
            confidence=0.75,
            formatted_address=results[0].get("display_name"),
        )
