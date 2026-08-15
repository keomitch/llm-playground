# src/news_sources/multi_rss.py
import feedparser
import logging
from datetime import datetime
from typing import List, Optional
from src.news_models import RawArticle

logger = logging.getLogger(__name__)

class MultiRSSAdapter:
    def __init__(self, feed_urls: List[str] = None, max_articles_per_feed: int = 5):
        self.feed_urls = feed_urls or []
        self.max_articles_per_feed = max_articles_per_feed

    def fetch(self, month: int, year: int) -> List[RawArticle]:
        articles = []
        for feed_url in self.feed_urls:
            try:
                feed = feedparser.parse(feed_url)
                if feed.bozo:
                    logger.warning(f"Feed parsing issue: {feed_url}")
                    continue
                count = 0
                for entry in feed.entries[:self.max_articles_per_feed]:
                    # Parse date
                    published = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published = datetime(*entry.updated_parsed[:6])

                    # Get summary/content
                    summary = getattr(entry, 'summary', '') or getattr(entry, 'description', '')
                    if not summary:
                        summary = entry.title

                    # Get source name
                    source = feed.feed.get('title', 'Unknown') if hasattr(feed, 'feed') else 'Unknown'

                    article = RawArticle(
                        title=entry.title,
                        summary=summary,
                        link=entry.link,
                        published_date=published,
                        source=source,
                        source_type="rss"
                    )
                    articles.append(article)
                    count += 1
                logger.debug(f"Fetched {count} from {feed_url}")
            except Exception as e:
                logger.error(f"Failed to fetch {feed_url}: {e}")
        return articles
