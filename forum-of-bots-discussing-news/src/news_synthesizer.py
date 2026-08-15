# src/news_synthesizer.py
import json
import logging
from typing import List, Dict, Any
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER

logger = logging.getLogger(__name__)

SYNTHESIS_SYSTEM = """Synthesize multiple chunk extractions into a monthly summary.

Return JSON with:
- narrative_summary: 2-3 paragraph summary
- overall_sentiment: "positive"/"negative"/"neutral"/"mixed"
- key_themes: 3-5 key themes
- key_events: 3-5 key events
- price_impact: "upward"/"downward"/"neutral"/"mixed"
- sentiment_confidence: 0.0-1.0
"""

def synthesize_month(chunk_results: List[Dict[str, Any]], month: int, year: int, provider: str = None) -> Dict[str, Any]:
    provider = provider or LLM_PROVIDER
    if not chunk_results:
        return {
            "narrative_summary": f"No news for {month}/{year}",
            "overall_sentiment": "neutral",
            "key_themes": "",
            "key_events": "",
            "price_impact": "neutral",
            "sentiment_confidence": 0.0
        }

    # Format chunks
    chunks_text = ""
    for i, r in enumerate(chunk_results, 1):
        chunks_text += f"--- Chunk {i} ---\n"
        chunks_text += f"Sentiment: {r.get('sentiment', '')}\n"
        chunks_text += f"Themes: {', '.join(r.get('themes', []))}\n"
        chunks_text += f"Events: {', '.join(r.get('events', []))}\n\n"

    llm = LLMClient(provider=provider)
    prompt = f"Month: {month}/{year}\n\n{chunks_text}"

    try:
        response = llm.generate(SYNTHESIS_SYSTEM, prompt, json_mode=True)
        data = json.loads(response)
        return {
            "narrative_summary": data.get("narrative_summary", ""),
            "overall_sentiment": data.get("overall_sentiment", "neutral"),
            "key_themes": data.get("key_themes", ""),
            "key_events": data.get("key_events", ""),
            "price_impact": data.get("price_impact", "neutral"),
            "sentiment_confidence": float(data.get("sentiment_confidence", 0.0))
        }
    except Exception as e:
        logger.error(f"Synthesis failed: {e}")
        return {
            "narrative_summary": f"Error synthesizing {month}/{year}",
            "overall_sentiment": "neutral",
            "key_themes": "",
            "key_events": "",
            "price_impact": "neutral",
            "sentiment_confidence": 0.0
        }
