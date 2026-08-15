# src/news_cleaner.py
import logging
from typing import List, Optional
from datetime import datetime
from src.news_models import RawArticle

logger = logging.getLogger(__name__)

class NewsCleaner:
    def __init__(self, min_summary_length: int = 10, dedup_by_link: bool = True):
        self.min_summary_length = min_summary_length
        self.dedup_by_link = dedup_by_link

    def clean(self, articles: List[RawArticle]) -> List[RawArticle]:
        if not articles:
            return []

        # Deduplicate
        if self.dedup_by_link:
            seen = set()
            unique = []
            for a in articles:
                if a.link not in seen:
                    seen.add(a.link)
                    unique.append(a)
            articles = unique

        # Filter invalid
        valid = []
        for a in articles:
            if not a.title or not a.title.strip():
                continue
            if len(a.summary.strip()) < self.min_summary_length:
                continue
            valid.append(a)

        # Clean text
        for a in valid:
            a.title = a.title.strip()
            a.summary = a.summary.strip()
            a.link = a.link.strip()

        logger.info(f"Cleaned: {len(valid)} articles")
        return valid
