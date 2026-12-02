from geo_news.nlp.extractor import extract_mentions
from geo_news.nlp.gazetteer import in_hk


def test_extracts_english_district_and_landmark() -> None:
    text = "Flooding in Sham Shui Po and Mong Kok closed roads."
    codes = {mention.district_code for mention in extract_mentions(text, "en")}
    assert {"HK-SS", "HK-YT"} <= codes


def test_extracts_traditional_chinese_district() -> None:
    text = "深水埗區多條道路水浸，市民出行受阻。"
    mentions = extract_mentions(text, "zh_hant")
    assert any(mention.district_code == "HK-SS" for mention in mentions)


def test_mentions_have_valid_spans() -> None:
    text = "Central and Western district is busy."
    for mention in extract_mentions(text, "en"):
        assert 0 <= mention.start < mention.end <= len(text)
        assert text[mention.start : mention.end]


def test_no_district_for_unrelated_text() -> None:
    mentions = extract_mentions("The Python conference opened in London.", "en")
    assert all(mention.district_code is None for mention in mentions)


def test_hk_bounding_box() -> None:
    assert in_hk(22.28, 114.15)
    assert not in_hk(51.5, -0.12)
