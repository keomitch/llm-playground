# src/news_cache.py
import json
import logging
from datetime import datetime, timedelta
from src.news_orchestrator import generate_news_narrative

logger = logging.getLogger(__name__)

# Global cache
_news_cache = {
    "month": None,
    "year": None,
    "narrative": {},
    "fetched_at": None
}

def refresh_news_cache(verbose: bool = False) -> dict:
    """
    Fetch and cache news for the last completed month.
    Called once at app startup.
    """
    global _news_cache
    
    today = datetime.now()
    first_day_current = today.replace(day=1)
    last_day_previous = first_day_current - timedelta(days=1)
    month, year = last_day_previous.month, last_day_previous.year
    
    if verbose:
        print(f"📰 Fetching news for {month}/{year}...")
    
    try:
        narrative = generate_news_narrative(month, year)
        _news_cache = {
            "month": month,
            "year": year,
            "narrative": narrative,
            "fetched_at": datetime.now().isoformat()
        }
        if verbose:
            print(f"✅ News cached for {month}/{year}")
        return _news_cache
    except Exception as e:
        logger.error(f"Failed to fetch news: {e}")
        _news_cache = {
            "month": month,
            "year": year,
            "narrative": {
                "narrative_summary": "Unable to fetch news. Please try again.",
                "overall_sentiment": "neutral",
                "key_themes": "",
                "key_events": "",
                "price_impact": "neutral",
                "sentiment_confidence": 0.0
            },
            "fetched_at": datetime.now().isoformat()
        }
        return _news_cache

def get_news_cache() -> dict:
    """Return cached news, refreshing if empty."""
    global _news_cache
    if not _news_cache.get("narrative"):
        return refresh_news_cache()
    return _news_cache
