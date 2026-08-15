# src/news_fetcher.py
import logging
from typing import List
from src.news_sources.multi_rss import MultiRSSAdapter
from src.news_cleaner import NewsCleaner
from src.news_relevance_filter import filter_relevant_articles
from src.news_models import RawArticle
from src.feed_manager import get_active_feeds
from src.config import MAX_ARTICLES_PER_MONTH, RELEVANCE_FILTER_ENABLED

logger = logging.getLogger(__name__)

def fetch_monthly_news(
    month: int,
    year: int,
    max_articles: int = MAX_ARTICLES_PER_MONTH,
    use_relevance_filter: bool = RELEVANCE_FILTER_ENABLED,
    verbose: bool = False
) -> List[RawArticle]:
    if verbose:
        logging.basicConfig(level=logging.DEBUG)

    feed_urls = get_active_feeds()
    logger.info(f"Fetching from {len(feed_urls)} feeds for {month}/{year}")

    adapter = MultiRSSAdapter(feed_urls=feed_urls, max_articles_per_feed=3)
    try:
        articles = adapter.fetch(month, year)
    except Exception as e:
        logger.error(f"Fetch failed: {e}")
        return []

    logger.info(f"Fetched {len(articles)} raw articles")

    cleaner = NewsCleaner()
    cleaned = cleaner.clean(articles)
    logger.info(f"After cleaning: {len(cleaned)} articles")

    if use_relevance_filter:
        filtered = filter_relevant_articles(cleaned)
        logger.info(f"After relevance filter: {len(filtered)} articles")
    else:
        filtered = cleaned

    if len(filtered) > max_articles:
        filtered = filtered[:max_articles]

    return filtered

