# src/suggestion_engine.py
import json
import logging
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER, USER_PROFILE_FILE

logger = logging.getLogger(__name__)

SUGGESTION_SYSTEM = """You are a personalized news curator. Your task is to generate 4 suggestions that match the user's interests.

**CRITICAL INSTRUCTIONS:**
- The user has expressed interest in specific topics. Your suggestions MUST be closely related to those interests.
- The user has also explicitly DISLIKED or SKIPPED some topics. You MUST AVOID suggesting anything similar to those topics.
- If the user's interests are broad (e.g., "geopolitics"), you can suggest specific geopolitical angles from the news.
- If the user's interests are narrow (e.g., "Saudi oil"), focus only on that.
- The suggestions should be diverse within the user's interest space, not across unrelated spaces.

Return ONLY JSON list of exactly 4 strings: ["suggestion1", "suggestion2", "suggestion3", "suggestion4"]"""

FALLBACK_SUGGESTIONS = [
    "What happened in the world this month?",
    "What are the key events to know?",
    "What's the economic outlook?",
    "What geopolitical tensions are emerging?"
]


def generate_suggestions(narrative: dict, count: int = 4, provider: str = None) -> list:
    provider = provider or LLM_PROVIDER

    if not narrative.get("narrative_summary"):
        logger.warning("No narrative summary. Using fallback.")
        return FALLBACK_SUGGESTIONS[:count]

    # Load user profile
    user_profile = {}
    try:
        with open(USER_PROFILE_FILE, "r") as f:
            user_profile = json.load(f)
    except FileNotFoundError:
        pass

    # Get user's top interests (based on profile topics)
    top_topics = user_profile.get("topics", {})
    sorted_topics = sorted(top_topics.items(), key=lambda x: x[1], reverse=True)[:5]
    top_interest_names = [t for t, w in sorted_topics]

    # Get clicked suggestions (liked)
    clicked = user_profile.get("clicked_suggestions", [])
    recent_clicks = [item["topic"] for item in clicked[-5:]]
    all_interests = list(set(top_interest_names + recent_clicks))

    # Get skipped suggestions (disliked) – avoid these
    skipped = user_profile.get("skipped_suggestions", [])
    recent_skips = [item["topic"] for item in skipped[-5:]]

    # If no interests yet, use default broad interests
    if not all_interests:
        all_interests = ["world news", "politics", "economy"]

    # Build a strong, interest-focused prompt with avoidance list
    prompt_parts = []
    prompt_parts.append(f"User's primary interests (MUST focus on these): {', '.join(all_interests)}")

    if recent_skips:
        prompt_parts.append(f"User has DISLIKED these topics (AVOID anything similar): {', '.join(recent_skips)}")

    prompt_parts.append(f"News narrative: {narrative['narrative_summary']}")
    if narrative.get("key_themes"):
        prompt_parts.append(f"Key themes in the news: {narrative['key_themes']}")
    if narrative.get("key_events"):
        prompt_parts.append(f"Key events in the news: {narrative['key_events']}")

    prompt = "\n".join(prompt_parts)

    try:
        llm = LLMClient(provider=provider)
        response = llm.generate(
            SUGGESTION_SYSTEM,
            prompt,
            max_tokens=400,
            json_mode=True
        )

        data = json.loads(response)
        if isinstance(data, list) and len(data) >= count:
            suggestions = data[:count]
            logger.info(f"Generated {len(suggestions)} suggestions: {suggestions}")
            return suggestions
        else:
            logger.warning(f"Invalid suggestion format: {data[:100]}")
            return FALLBACK_SUGGESTIONS[:count]

    except Exception as e:
        logger.error(f"Suggestion generation failed: {e}")
        return FALLBACK_SUGGESTIONS[:count]


def get_suggestion_topics() -> list:
    from src.news_cache import get_news_cache
    cache = get_news_cache()
    narrative = cache.get("narrative", {})
    return generate_suggestions(narrative)
