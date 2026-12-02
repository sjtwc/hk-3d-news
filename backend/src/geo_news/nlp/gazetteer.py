"""Hong Kong district gazetteer and deterministic mention matching.

The geometry in the seed file is a demo approximation. Replace it with the
authoritative DATA.GOV.HK boundary dataset before production (see research R5).
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class DistrictInfo:
    code: str
    name_en: str
    name_zh_hant: str
    aliases: tuple[str, ...]
    lat: float
    lon: float


DISTRICTS: tuple[DistrictInfo, ...] = (
    DistrictInfo(
        "HK-CW",
        "Central and Western",
        "中西區",
        ("Central", "Admiralty", "Sheung Wan", "Sai Ying Pun", "Kennedy Town"),
        22.286,
        114.150,
    ),
    DistrictInfo(
        "HK-EA",
        "Eastern",
        "東區",
        ("North Point", "Quarry Bay", "Tai Koo", "Sai Wan Ho", "Shau Kei Wan", "Chai Wan"),
        22.284,
        114.224,
    ),
    DistrictInfo(
        "HK-IS",
        "Islands",
        "離島區",
        ("Lantau", "Tung Chung", "Cheung Chau", "Lamma", "Discovery Bay", "Mui Wo"),
        22.261,
        113.946,
    ),
    DistrictInfo(
        "HK-KC",
        "Kowloon City",
        "九龍城區",
        ("Kowloon City", "Hung Hom", "Kowloon Tong", "To Kwa Wan", "Ho Man Tin"),
        22.330,
        114.187,
    ),
    DistrictInfo("HK-KT", "Kwai Tsing", "葵青區", ("Kwai Chung", "Tsing Yi", "Kwai Fong"), 22.354, 114.130),
    DistrictInfo(
        "HK-KU",
        "Kwun Tong",
        "觀塘區",
        ("Kwun Tong", "Kowloon Bay", "Ngau Tau Kok", "Lam Tin", "Yau Tong"),
        22.313,
        114.226,
    ),
    DistrictInfo("HK-NO", "North", "北區", ("Sheung Shui", "Fanling", "Ta Kwu Ling"), 22.494, 114.138),
    DistrictInfo("HK-SK", "Sai Kung", "西貢區", ("Sai Kung", "Tseung Kwan O", "Clear Water Bay"), 22.382, 114.270),
    DistrictInfo(
        "HK-ST", "Sha Tin", "沙田區", ("Sha Tin", "Shatin", "Ma On Shan", "Fo Tan", "Tai Wai"), 22.377, 114.197
    ),
    DistrictInfo(
        "HK-SS",
        "Sham Shui Po",
        "深水埗區",
        ("Sham Shui Po", "Cheung Sha Wan", "Lai Chi Kok", "Shek Kip Mei"),
        22.330,
        114.162,
    ),
    DistrictInfo(
        "HK-SO",
        "Southern",
        "南區",
        ("Aberdeen", "Stanley", "Ap Lei Chau", "Repulse Bay", "Pok Fu Lam"),
        22.246,
        114.158,
    ),
    DistrictInfo("HK-TP", "Tai Po", "大埔區", ("Tai Po", "Tai Mei Tuk"), 22.450, 114.164),
    DistrictInfo("HK-TW", "Tsuen Wan", "荃灣區", ("Tsuen Wan", "Tsuen King Circuit"), 22.371, 114.114),
    DistrictInfo("HK-TM", "Tuen Mun", "屯門區", ("Tuen Mun", "Tuen Mun Town"), 22.391, 113.977),
    DistrictInfo("HK-WC", "Wan Chai", "灣仔區", ("Wan Chai", "Causeway Bay", "Happy Valley"), 22.279, 114.175),
    DistrictInfo("HK-WT", "Wong Tai Sin", "黃大仙區", ("Wong Tai Sin", "Diamond Hill", "San Po Kong"), 22.342, 114.196),
    DistrictInfo(
        "HK-YT",
        "Yau Tsim Mong",
        "油尖旺區",
        ("Yau Tsim Mong", "Mong Kok", "Tsim Sha Tsui", "Yau Ma Tei", "Jordan", "Tai Kok Tsui"),
        22.312,
        114.170,
    ),
    DistrictInfo("HK-YL", "Yuen Long", "元朗區", ("Yuen Long", "Tin Shui Wai", "Kam Tin"), 22.445, 114.022),
)

BY_CODE = {district.code: district for district in DISTRICTS}
HK_BBOX = (22.13, 22.57, 113.82, 114.51)  # south, north, west, east
HK_NAMES = ("Hong Kong", "HKSAR", "香港", "港九", "新界")


def _patterns() -> list[tuple[re.Pattern[str], DistrictInfo, str]]:
    entries: list[tuple[re.Pattern[str], DistrictInfo, str]] = []
    for district in DISTRICTS:
        zh_base = district.name_zh_hant.removesuffix("區")
        for alias in sorted(
            {district.name_en, district.name_zh_hant, zh_base, *district.aliases},
            key=len,
            reverse=True,
        ):
            if alias.isascii():
                pattern = re.compile(rf"(?<![A-Za-z]){re.escape(alias)}(?![A-Za-z])", re.IGNORECASE)
            else:
                pattern = re.compile(re.escape(alias))
            entries.append((pattern, district, alias))
    return entries


_PATTERNS = _patterns()


@dataclass(frozen=True)
class DistrictMention:
    district_code: str
    surface: str
    start: int
    end: int
    confidence: float


def find_district_mentions(text: str) -> list[DistrictMention]:
    """Return non-overlapping district mentions with character spans."""

    found: list[DistrictMention] = []
    occupied: list[tuple[int, int]] = []
    for pattern, district, alias in _PATTERNS:
        for match in pattern.finditer(text):
            start, end = match.span()
            if any(start < other_end and end > other_start for other_start, other_end in occupied):
                continue
            occupied.append((start, end))
            found.append(
                DistrictMention(
                    district_code=district.code,
                    surface=match.group(0),
                    start=start,
                    end=end,
                    confidence=(0.95 if alias in (district.name_en, district.name_zh_hant) else 0.9),
                )
            )
    return sorted(found, key=lambda item: item.start)


def is_hk_relevant(text: str) -> bool:
    """Return True when the text references Hong Kong or a known HK place."""

    if any(name.lower() in text.lower() for name in HK_NAMES):
        return True
    return bool(find_district_mentions(text))


def district_for_place(text: str) -> DistrictInfo | None:
    mentions = find_district_mentions(text)
    return BY_CODE.get(mentions[0].district_code) if mentions else None


def in_hk(lat: float, lon: float) -> bool:
    south, north, west, east = HK_BBOX
    return south <= lat <= north and west <= lon <= east
