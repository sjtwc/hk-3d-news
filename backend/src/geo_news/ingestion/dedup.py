"""URL normalization, hashing, and near-duplicate detection."""

from __future__ import annotations

import hashlib
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING_PREFIXES = ("utm_", "fbclid", "gclid", "mc_", "ref", "source", "cmpid")
TOKEN_RE = re.compile(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]")


def canonicalize_url(url: str) -> str:
    """Strip tracking parameters, fragments, and trailing slashes."""

    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower() or "https"
    host = (parts.hostname or "").lower()
    if parts.port and parts.port not in (80, 443):
        host = f"{host}:{parts.port}"
    path = parts.path.rstrip("/") or "/"
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith(TRACKING_PREFIXES)
    ]
    return urlunsplit((scheme, host, path, urlencode(sorted(query)), ""))


def url_hash(url: str) -> str:
    return hashlib.sha256(canonicalize_url(url).encode("utf-8")).hexdigest()


def content_hash(title: str, body: str) -> str:
    normalized = re.sub(r"\s+", " ", f"{title}\n{body}").strip().casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _token_hash(token: str) -> int:
    digest = hashlib.md5(token.casefold().encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def simhash(title: str, body: str) -> int:
    """Compute a 64-bit SimHash over title and body tokens."""

    counts: dict[str, int] = {}
    for token in TOKEN_RE.findall(f"{title} {body}".casefold()):
        counts[token] = counts.get(token, 0) + 1
    if not counts:
        return 0
    vector = [0] * 64
    for token, weight in counts.items():
        value = _token_hash(token)
        for bit in range(64):
            vector[bit] += weight if value & (1 << bit) else -weight
    result = 0
    for bit, score in enumerate(vector):
        if score > 0:
            result |= 1 << bit
    # PostgreSQL BIGINT is signed; wrap the unsigned 64-bit value.
    if result >= 1 << 63:
        result -= 1 << 64
    return result


def hamming_distance(left: int, right: int) -> int:
    mask = (1 << 64) - 1
    return ((left & mask) ^ (right & mask)).bit_count()


def is_near_duplicate(left: int, right: int, threshold: int = 4) -> bool:
    return hamming_distance(left, right) <= threshold
