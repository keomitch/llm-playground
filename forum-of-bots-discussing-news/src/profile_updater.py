# src/profile_updater.py
import json
import logging
from datetime import datetime
from src.llm_client import LLMClient
from src.config import USER_PROFILE_FILE, LLM_PROVIDER

logger = logging.getLogger(__name__)

PROFILE_UPDATE_SYSTEM = """Extract the main topics from the user's question.
Return a JSON list of topic strings (3-5 topics)."""


def update_profile_from_question(question: str):
    """Extract topics from user question and update profile."""
    llm = LLMClient(provider=LLM_PROVIDER)
    try:
        response = llm.generate(
            PROFILE_UPDATE_SYSTEM,
            f"User question: {question}",
            max_tokens=150,
            json_mode=True
        )
        topics = json.loads(response)
        if not isinstance(topics, list):
            return

        with open(USER_PROFILE_FILE, "r") as f:
            profile = json.load(f)

        if "topics" not in profile:
            profile["topics"] = {}

        for t in topics:
            if t in profile["topics"]:
                profile["topics"][t] = min(profile["topics"][t] + 0.1, 1.0)
            else:
                profile["topics"][t] = 0.5

        for t in list(profile["topics"].keys()):
            if t not in topics:
                profile["topics"][t] = max(profile["topics"][t] - 0.02, 0.1)

        profile["topics"] = {t: w for t, w in profile["topics"].items() if w >= 0.1}

        if "questions_asked" not in profile:
            profile["questions_asked"] = []
        profile["questions_asked"].append({
            "question": question,
            "timestamp": datetime.now().isoformat()
        })
        profile["questions_asked"] = profile["questions_asked"][-50:]

        with open(USER_PROFILE_FILE, "w") as f:
            json.dump(profile, f, indent=2)

        logger.info(f"Updated profile with topics: {topics}")

    except Exception as e:
        logger.error(f"Profile update failed: {e}")


def record_clicked_suggestion(topic: str):
    """Record a suggestion topic that the user clicked (liked)."""
    try:
        with open(USER_PROFILE_FILE, "r") as f:
            profile = json.load(f)
    except FileNotFoundError:
        profile = {}

    if "clicked_suggestions" not in profile:
        profile["clicked_suggestions"] = []

    profile["clicked_suggestions"].append({
        "topic": topic,
        "timestamp": datetime.now().isoformat()
    })
    profile["clicked_suggestions"] = profile["clicked_suggestions"][-20:]

    with open(USER_PROFILE_FILE, "w") as f:
        json.dump(profile, f, indent=2)

    logger.info(f"Recorded clicked suggestion: {topic[:40]}...")


def record_skipped_suggestions(suggestions: list):
    """Record a list of suggestion topics that the user skipped (disliked)."""
    if not suggestions:
        return
    try:
        with open(USER_PROFILE_FILE, "r") as f:
            profile = json.load(f)
    except FileNotFoundError:
        profile = {}

    if "skipped_suggestions" not in profile:
        profile["skipped_suggestions"] = []

    for topic in suggestions:
        profile["skipped_suggestions"].append({
            "topic": topic,
            "timestamp": datetime.now().isoformat()
        })

    # Keep only last 30 skipped topics to avoid unlimited growth
    profile["skipped_suggestions"] = profile["skipped_suggestions"][-30:]

    with open(USER_PROFILE_FILE, "w") as f:
        json.dump(profile, f, indent=2)

    logger.info(f"Recorded {len(suggestions)} skipped suggestions.")
