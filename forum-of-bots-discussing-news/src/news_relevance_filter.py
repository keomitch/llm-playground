# src/news_relevance_filter.py
import json
import logging
from typing import List
from src.news_models import RawArticle
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER

logger = logging.getLogger(__name__)

RELEVANCE_SYSTEM = """You are a news filter. Determine if an article is relevant to the user's interests.

Return ONLY JSON: {"relevant": true/false, "reason": "brief reason"}"""

def filter_relevant_articles(articles: List[RawArticle], provider: str = None) -> List[RawArticle]:
    if not articles:
        return []
    provider = provider or LLM_PROVIDER
    llm = LLMClient(provider=provider)
    relevant = []

    for article in articles:
        try:
            prompt = f"Title: {article.title}\nSummary: {article.summary}"
            response = llm.generate(RELEVANCE_SYSTEM, prompt, max_tokens=100, json_mode=True)
            data = json.loads(response)
            if data.get("relevant", False):
                relevant.append(article)
        except Exception as e:
            logger.warning(f"Relevance check failed for {article.title[:30]}: {e}")
            # Keep on error (fail open)
            relevant.append(article)

    logger.info(f"Relevance filter: kept {len(relevant)}/{len(articles)}")
    return relevant
