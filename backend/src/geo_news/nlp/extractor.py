"""Mention extraction combining the gazetteer and optional spaCy entities."""

from __future__ import annotations

from dataclasses import dataclass

from geo_news.nlp.gazetteer import BY_CODE, find_district_mentions
from geo_news.nlp.pipelines import extract_spacy_entities


@dataclass(frozen=True)
class MentionCandidate:
    surface: str
    normalized: str
    start: int
    end: int
    kind: str
    confidence: float
    district_code: str | None


def extract_mentions(text: str, language: str) -> list[MentionCandidate]:
    """Return district/landmark candidates, preferring gazetteer matches."""

    candidates: list[MentionCandidate] = []
    occupied: list[tuple[int, int]] = []

    for mention in find_district_mentions(text):
        occupied.append((mention.start, mention.end))
        candidates.append(
            MentionCandidate(
                surface=mention.surface,
                normalized=mention.surface.casefold(),
                start=mention.start,
                end=mention.end,
                kind="district",
                confidence=mention.confidence,
                district_code=mention.district_code,
            )
        )

    for entity in extract_spacy_entities(text, language):
        if any(entity.start < end and entity.end > start for start, end in occupied):
            continue
        # spaCy gives us a GPE/LOC/FAC; only keep it when it maps to a known district alias.
        matches = find_district_mentions(entity.text)
        if matches:
            match = matches[0]
            candidates.append(
                MentionCandidate(
                    surface=entity.text,
                    normalized=entity.text.casefold(),
                    start=entity.start,
                    end=entity.end,
                    kind="district",
                    confidence=0.8,
                    district_code=match.district_code,
                )
            )
            occupied.append((entity.start, entity.end))
        else:
            candidates.append(
                MentionCandidate(
                    surface=entity.text,
                    normalized=entity.text.casefold(),
                    start=entity.start,
                    end=entity.end,
                    kind="ambiguous",
                    confidence=0.3,
                    district_code=None,
                )
            )

    return sorted(candidates, key=lambda candidate: candidate.start)


def district_name(code: str) -> str | None:
    district = BY_CODE.get(code)
    return district.name_en if district else None
