from geo_news.ingestion.dedup import (
    canonicalize_url,
    content_hash,
    hamming_distance,
    is_near_duplicate,
    simhash,
    url_hash,
)


def test_canonicalize_strips_tracking_fragment_and_slash() -> None:
    url = "HTTPS://News.Example.com/story/?utm_source=x&b=2&a=1#section"
    assert canonicalize_url(url) == "https://news.example.com/story?a=1&b=2"


def test_url_hash_is_stable_across_tracking_parameters() -> None:
    left = url_hash("https://news.example.com/story?utm_medium=social")
    right = url_hash("https://news.example.com/story/")
    assert left == right


def test_content_hash_normalizes_whitespace_and_case() -> None:
    assert content_hash("Title", "Body  text") == content_hash("title", "body text")


def test_simhash_detects_near_duplicates() -> None:
    left = simhash("Central flooding closes shops", "Heavy rain flooded Central and Sheung Wan.")
    right = simhash("Central flooding closes shops", "Heavy rain flooded Central and Sheung Wan today.")
    different = simhash("Tsim Sha Tsui visitors", "Retail sales rose in Mong Kok.")
    assert hamming_distance(left, right) <= 8
    assert is_near_duplicate(left, right, threshold=8)
    assert not is_near_duplicate(left, different, threshold=4)
