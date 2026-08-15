# src/config.py
import os

# === Environment Variables ===
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found in environment variables")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-v4-flash")

# === RSSHub Configuration ===
RSSHUB_BASE = "https://rsshub.app"

# === Seed Feeds (bootstrapping) ===
SEED_FEEDS = [
    # English
    "http://feeds.bbci.co.uk/news/world/rss.xml",
    "http://feeds.reuters.com/reuters/topNews",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "https://www.theguardian.com/world/rss",
    "https://feeds.npr.org/1001/rss.xml",
    # Multilingual (LLM will translate to English)
    "https://rsshub.app/google/news/world?hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    "https://rsshub.app/google/news/world?hl=ar&gl=AR&ceid=AR:ar",
    "https://rsshub.app/google/news/world?hl=es&gl=ES&ceid=ES:es",
    "https://rsshub.app/google/news/world?hl=fr&gl=FR&ceid=FR:fr",
    "https://rsshub.app/google/news/world?hl=id&gl=ID&ceid=ID:id",
]

# === File Paths ===
SOURCE_LIBRARY_FILE = "data/source_library.json"
USER_PROFILE_FILE = "data/user_profile.json"
OUTPUT_CSV = "output/news_data.csv"

# === News Pipeline Settings ===
MAX_ARTICLES_PER_MONTH = 20
CHUNK_SIZE = 5
RELEVANCE_FILTER_ENABLED = True
