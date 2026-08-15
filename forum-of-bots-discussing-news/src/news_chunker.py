# src/news_chunker.py
from typing import List
from datetime import datetime
from src.news_models import RawArticle

def chunk_articles(articles: List[RawArticle], chunk_size: int = 5) -> List[List[RawArticle]]:
    if not articles:
        return []
    # Sort by date (newest first)
    for a in articles:
        if a.published_date and a.published_date.tzinfo:
            a.published_date = a.published_date.replace(tzinfo=None)
    articles = sorted(articles, key=lambda a: a.published_date or datetime.min, reverse=True)

    chunks = []
    for i in range(0, len(articles), chunk_size):
        chunks.append(articles[i:i+chunk_size])
    return chunks
