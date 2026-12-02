from __future__ import annotations

import httpx
import pytest
import respx

from geo_news.core.config import get_settings
from geo_news.geocoding.google import GoogleGeocoder
from geo_news.geocoding.nominatim import NominatimGeocoder


@pytest.mark.asyncio
async def test_google_accepts_a_hong_kong_result() -> None:
    geocoder = GoogleGeocoder()
    geocoder._settings.google_maps_api_key = "test-key"
    payload = {
        "results": [
            {
                "geometry": {"location": {"lat": 22.286, "lng": 114.15}},
                "formatted_address": "Central, Hong Kong",
            }
        ]
    }
    with respx.mock:
        respx.get("https://maps.googleapis.com/maps/api/geocode/json").mock(
            return_value=httpx.Response(200, json=payload)
        )
        result = await geocoder.geocode("Central")
    assert result is not None
    assert result.method == "google"
    assert result.formatted_address == "Central, Hong Kong"


@pytest.mark.asyncio
async def test_google_rejects_out_of_hong_kong_results() -> None:
    geocoder = GoogleGeocoder()
    geocoder._settings.google_maps_api_key = "test-key"
    payload = {"results": [{"geometry": {"location": {"lat": 51.5, "lng": -0.12}}}]}
    with respx.mock:
        respx.get("https://maps.googleapis.com/maps/api/geocode/json").mock(
            return_value=httpx.Response(200, json=payload)
        )
        assert await geocoder.geocode("London") is None


@pytest.mark.asyncio
async def test_google_without_key_returns_none() -> None:
    geocoder = GoogleGeocoder()
    geocoder._settings.google_maps_api_key = None
    assert await geocoder.geocode("Central") is None


@pytest.mark.asyncio
async def test_nominatim_accepts_a_hong_kong_result() -> None:
    geocoder = NominatimGeocoder()
    get_settings().nominatim_min_interval_seconds = 0
    payload = [{"lat": "22.286", "lon": "114.15", "display_name": "Central, Hong Kong"}]
    with respx.mock:
        respx.get("https://nominatim.openstreetmap.org/search").mock(return_value=httpx.Response(200, json=payload))
        result = await geocoder.geocode("Central")
    assert result is not None
    assert result.method == "nominatim"


@pytest.mark.asyncio
async def test_nominatim_handles_empty_and_error_responses() -> None:
    geocoder = NominatimGeocoder()
    get_settings().nominatim_min_interval_seconds = 0
    with respx.mock:
        respx.get("https://nominatim.openstreetmap.org/search").mock(return_value=httpx.Response(200, json=[]))
        assert await geocoder.geocode("Nowhere") is None
    with respx.mock:
        respx.get("https://nominatim.openstreetmap.org/search").mock(return_value=httpx.Response(500))
        assert await geocoder.geocode("Nowhere") is None
