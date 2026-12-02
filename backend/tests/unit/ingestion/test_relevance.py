from geo_news.ingestion.relevance import is_relevant


def test_retains_story_naming_a_district() -> None:
    assert is_relevant(
        "Flooding hits Central and Western",
        "Shops in Sheung Wan closed after heavy rain.",
    )


def test_retains_story_naming_hong_kong() -> None:
    assert is_relevant("Hong Kong markets rally", "The Hang Seng index rose today.")


def test_retains_traditional_chinese_story() -> None:
    assert is_relevant("深水埗暴雨後交通混亂", "深水埗區多條道路水浸。")


def test_rejects_unrelated_story() -> None:
    assert not is_relevant("London gallery opens", "A new exhibition opened in London.")
