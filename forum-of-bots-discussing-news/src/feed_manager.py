# src/feed_manager.py
import json
import logging
from typing import List, Dict, Any
from src.config import SOURCE_LIBRARY_FILE, SEED_FEEDS
from src.source_discovery import discover_new_sources

logger = logging.getLogger(__name__)

def load_library() -> Dict[str, Any]:
    try:
        with open(SOURCE_LIBRARY_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"sources": []}

def save_library(library: Dict[str, Any]):
    with open(SOURCE_LIBRARY_FILE, "w") as f:
        json.dump(library, f, indent=2)

def get_active_feeds() -> List[str]:
    lib = load_library()
    urls = list(SEED_FEEDS)
    for src in lib.get("sources", []):
        if src.get("active", True):
            urls.append(src["url"])
    return urls

def add_discovered_source(url: str, name: str, platform: str = None):
    lib = load_library()
    if any(s["url"] == url for s in lib["sources"]):
        return
    lib["sources"].append({
        "url": url,
        "name": name,
        "platform": platform,
        "active": True,
        "added_date": __import__("datetime").datetime.now().isoformat(),
        "engagement_score": 0.0
    })
    save_library(lib)

def run_startup_discovery(profile: Dict[str, Any]):
    logger.info("Running startup source discovery...")
    new_sources = discover_new_sources(profile)
    for src in new_sources:
        add_discovered_source(src["url"], src["name"], src.get("platform"))
    logger.info(f"Added {len(new_sources)} new sources.")
