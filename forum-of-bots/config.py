# config.py
import os
from dotenv import load_dotenv

if os.path.exists(".env"):
    load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found in environment variables")

MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-v4-flash")

# Path to the fine‑tuned Conductor model
CONDUCTOR_MODEL_PATH = os.getenv("CONDUCTOR_MODEL_PATH", "./conductor_model")
