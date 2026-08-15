# src/source_discovery.py
import json
import logging
from typing import List, Dict, Any
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER, RSSHUB_BASE

logger = logging.getLogger(__name__)

DISCOVERY_SYSTEM = """You are a news source discovery agent.
Given a user's interests, suggest 5 niche sources (blogs, Substacks, YouTube, Reddit, etc.).

For each source provide:
- name: readable title
- platform: one of [wordpress, substack, medium, ghost, youtube, reddit, twitter, rss]
- identifier: handle or ID (or direct RSS URL if platform is rss)
- why: why this source is valuable

Return ONLY JSON list.
"""

def discover_new_sources(profile: Dict[str, Any]) -> List[Dict[str, str]]:
    topics = profile.get("topics", {})
    if not topics:
        topics = {"world news": 1.0}
    topic_text = ", ".join([f"{t} (weight {w:.2f})" for t, w in topics.items()])

    llm = LLMClient(provider=LLM_PROVIDER)
    prompt = f"User interests: {topic_text}. Suggest 5 niche sources."

    try:
        response = llm.generate(DISCOVERY_SYSTEM, prompt, json_mode=True)
        data = json.loads(response)
        if not isinstance(data, list):
            return []

        sources = []
        for item in data:
            platform = item.get("platform", "").lower()
            identifier = item.get("identifier", "")
            if not identifier:
                continue

            # Build RSSHub URL or direct RSS
            if platform == "substack":
                url = f"{RSSHUB_BASE}/substack/profile/@{identifier}"
            elif platform == "medium":
                url = f"{RSSHUB_BASE}/medium/@{identifier}"
            elif platform == "wordpress":
                url = f"{RSSHUB_BASE}/wordpress/site/{identifier}"
            elif platform == "youtube":
                url = f"{RSSHUB_BASE}/youtube/channel/{identifier}"
            elif platform == "reddit":
                url = f"{RSSHUB_BASE}/reddit/r/{identifier}"
            elif platform == "twitter":
                url = f"{RSSHUB_BASE}/twitter/user/{identifier}"
            elif platform == "rss" and identifier.startswith("http"):
                url = identifier
            else:
                continue

            sources.append({
                "url": url,
                "name": item.get("name", identifier),
                "platform": platform,
                "why": item.get("why", "")
            })
        return sources
    except Exception as e:
        logger.error(f"Discovery failed: {e}")
        return []
