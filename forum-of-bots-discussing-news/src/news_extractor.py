# src/news_extractor.py
import json
import logging
from typing import Dict, Any
from src.news_models import ArticleChunk
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM = """Extract structured information from these news articles.

Return JSON with:
- month: month/year string
- sentiment: "positive"/"negative"/"neutral"/"mixed"
- themes: list of key themes (3-5)
- events: list of key events (3-5)
- price_impact: "upward"/"downward"/"neutral"/"mixed"
- confidence: 0.0-1.0
"""

def extract_chunk(chunk: ArticleChunk, provider: str = None) -> Dict[str, Any]:
    provider = provider or LLM_PROVIDER
    llm = LLMClient(provider=provider)
    prompt = f"Month: {chunk.month}/{chunk.year}\n\nArticles:\n{chunk.to_text()}"

    try:
        response = llm.generate(EXTRACTION_SYSTEM, prompt, json_mode=True)
        data = json.loads(response)
        return {
            "month": data.get("month", f"{chunk.month}/{chunk.year}"),
            "sentiment": data.get("sentiment", "neutral"),
            "themes": data.get("themes", []),
            "events": data.get("events", []),
            "price_impact": data.get("price_impact", "neutral"),
            "confidence": float(data.get("confidence", 0.5))
        }
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return {
            "month": f"{chunk.month}/{chunk.year}",
            "sentiment": "neutral",
            "themes": [],
            "events": [],
            "price_impact": "neutral",
            "confidence": 0.0
        }
