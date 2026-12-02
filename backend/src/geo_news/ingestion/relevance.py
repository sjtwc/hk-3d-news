"""Hong Kong relevance filtering."""

from geo_news.nlp.gazetteer import is_hk_relevant


def is_relevant(title: str, body: str) -> bool:
    """Retain a story only when it references Hong Kong or an HK place."""

    return is_hk_relevant(f"{title}\n{body}")
