from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest

from geo_news.domain.enums import ReportReason
from geo_news.domain.schemas import ReportCreate
from geo_news.services.reports import create_report


class FakeResult:
    def __init__(self, district: object | None) -> None:
        self._district = district

    def scalar_one_or_none(self) -> object | None:
        return self._district


class FakeDistrict:
    id = uuid.uuid4()
    code = "HK-CW"


class FakeSession:
    def __init__(self, district: object | None) -> None:
        self.district = district
        self.added: list[object] = []

    async def execute(self, _stmt: object) -> FakeResult:
        return FakeResult(self.district)

    def add(self, obj: object) -> None:
        self.added.append(obj)
        obj.id = uuid.uuid4()  # type: ignore[attr-defined]
        obj.created_at = datetime.now(UTC)  # type: ignore[attr-defined]
        obj.status = "open"  # type: ignore[attr-defined]

    async def commit(self) -> None:
        return None

    async def refresh(self, _obj: object) -> None:
        return None


@pytest.mark.asyncio
async def test_create_report_persists_for_a_known_district() -> None:
    session = FakeSession(FakeDistrict())
    report = await create_report(
        session,  # type: ignore[arg-type]
        ReportCreate(district_code="HK-CW", reason=ReportReason.WRONG_DISTRICT, note="test"),
    )
    assert report is not None
    assert report.district_code == "HK-CW"
    assert report.status == "open"
    assert session.added


@pytest.mark.asyncio
async def test_create_report_rejects_unknown_district() -> None:
    session = FakeSession(None)
    report = await create_report(
        session,  # type: ignore[arg-type]
        ReportCreate(district_code="HK-ZZ", reason=ReportReason.OTHER),
    )
    assert report is None
