# src/news_models.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any

@dataclass
class RawArticle:
    title: str
    summary: str
    link: str
    published_date: Optional[datetime] = None
    published_raw: str = ""
    source: str = "Unknown"
    source_type: str = "rss"
    full_text: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.title or not self.title.strip():
            raise ValueError("Article title cannot be empty")
        if not self.link.startswith(("http://", "https://")):
            raise ValueError(f"Invalid link: {self.link}")
        if len(self.summary) > 500:
            self.summary = self.summary[:500] + "..."
        if self.published_date and self.published_date.tzinfo:
            self.published_date = self.published_date.replace(tzinfo=None)

@dataclass
class ArticleChunk:
    chunk_id: int
    articles: List[RawArticle]
    month: int
    year: int

    def to_text(self) -> str:
        lines = []
        for i, article in enumerate(self.articles, 1):
            lines.append(f"--- Article {i} ---")
            lines.append(f"Title: {article.title}")
            lines.append(f"Source: {article.source}")
            if article.published_date:
                lines.append(f"Date: {article.published_date.strftime('%d %B %Y')}")
            lines.append(f"Summary: {article.summary}")
            lines.append("")
        return "\n".join(lines)
