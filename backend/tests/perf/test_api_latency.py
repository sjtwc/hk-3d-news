"""API latency checks against a running API (RUN_PERF=1)."""

from __future__ import annotations

import os
import time

import httpx
import pytest

pytestmark = pytest.mark.skipif(os.getenv("RUN_PERF") != "1", reason="requires a running API (RUN_PERF=1)")

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/v1")


@pytest.mark.asyncio
async def test_read_endpoints_within_budget() -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        for path, budget in (("/markers", 0.3), ("/districts", 0.3), ("/meta", 0.3)):
            samples = []
            for _ in range(10):
                started = time.perf_counter()
                response = await client.get(f"{BASE}{path}")
                samples.append(time.perf_counter() - started)
                assert response.status_code == 200
            p95 = sorted(samples)[int(len(samples) * 0.95) - 1]
            assert p95 <= budget, f"{path} p95 {p95:.3f}s exceeds {budget}s"


@pytest.mark.asyncio
async def test_report_endpoint_within_write_budget() -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        started = time.perf_counter()
        response = await client.post(
            f"{BASE}/reports",
            json={"district_code": "HK-CW", "reason": "other", "note": "perf"},
        )
        elapsed = time.perf_counter() - started
        assert response.status_code == 201
        assert elapsed <= 0.5
