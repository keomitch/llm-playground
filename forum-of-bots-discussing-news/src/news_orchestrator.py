# src/news_orchestrator.py
import logging
from src.news_fetcher import fetch_monthly_news
from src.news_chunker import chunk_articles
from src.news_extractor import extract_chunk
from src.news_synthesizer import synthesize_month
from src.news_models import ArticleChunk
from src.config import LLM_PROVIDER

logger = logging.getLogger(__name__)

def generate_news_narrative(month: int, year: int) -> dict:
    articles = fetch_monthly_news(month, year)
    if not articles:
        return {
            "narrative_summary": f"No news found for {month}/{year}.",
            "overall_sentiment": "neutral",
            "key_themes": "",
            "key_events": "",
            "price_impact": "neutral",
            "sentiment_confidence": 0.0
        }
    chunks = chunk_articles(articles, chunk_size=5)
    chunk_results = []
    for i, chunk_list in enumerate(chunks):
        chunk = ArticleChunk(i, chunk_list, month, year)
        result = extract_chunk(chunk)
        chunk_results.append(result)
    summary = synthesize_month(chunk_results, month, year)
    # No translation – LLM already outputs in English
    return summary

def format_forum_prompt(question: str, month: int, year: int, narrative: dict) -> str:
    return f"""
Question from user: {question}

News summary for {month}/{year}:
{narrative.get('narrative_summary', 'No summary available.')}

Key themes: {narrative.get('key_themes', '')}
Key events: {narrative.get('key_events', '')}
Overall sentiment: {narrative.get('overall_sentiment', 'neutral')}
Price impact: {narrative.get('price_impact', 'neutral')}

Let's discuss this news in depth.
"""
