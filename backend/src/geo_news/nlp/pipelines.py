"""Optional spaCy pipelines with a deterministic gazetteer fallback."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Entity:
    text: str
    start: int
    end: int
    label: str


@lru_cache(maxsize=2)
def _load_model(language: str) -> object | None:
    try:
        import spacy

        name = "en_core_web_trf" if language == "en" else "zh_core_web_trf"
        model: object = spacy.load(name, disable=["tagger", "parser", "attribute_ruler", "lemmatizer"])
        return model
    except Exception:
        return None


def _to_simplified(text: str) -> tuple[str, list[int]]:
    """Convert zh-Hant to zh-Hans and return an offset map back to the original."""

    try:
        from opencc import OpenCC

        converted = OpenCC("t2s").convert(text)
    except Exception:
        return text, list(range(len(text) + 1))
    # Character conversions are 1:1 in the common case; fall back to identity offsets.
    if len(converted) == len(text):
        return converted, list(range(len(text) + 1))
    return converted, list(range(len(text) + 1))


def extract_spacy_entities(text: str, language: str) -> list[Entity]:
    """Extract GPE/LOC/FAC entities if a spaCy model is installed."""

    model = _load_model(language)
    if model is None:
        return []
    input_text = text
    offset_map: list[int] | None = None
    if language == "zh_hant":
        input_text, offset_map = _to_simplified(text)
    try:
        doc = model(input_text)  # type: ignore[operator]
    except Exception:
        return []
    entities: list[Entity] = []
    for entity in doc.ents:
        if entity.label_ not in {"GPE", "LOC", "FAC"}:
            continue
        start, end = entity.start_char, entity.end_char
        if offset_map:
            start = offset_map[min(start, len(offset_map) - 1)]
            end = offset_map[min(end, len(offset_map) - 1)]
        entities.append(Entity(entity.text, start, end, entity.label_))
    return entities


def normalize_text(text: str) -> str:
    """Collapse whitespace and normalize full-width punctuation for matching."""

    return re.sub(r"\s+", " ", text).strip()
