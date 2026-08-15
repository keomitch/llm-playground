# llm_client.py
import time
import re
import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from openai import OpenAI
from config import DEEPSEEK_API_KEY, MODEL_NAME, CONDUCTOR_MODEL_PATH

# ============================================================
# 1. DistilBERT Conductor (Classification)
# ============================================================

CONDUCTOR_TOKENIZER = None
CONDUCTOR_MODEL = None
CONDUCTOR_DEVICE = torch.device("cpu")
CONDUCTOR_LOADED = False
CONDUCTOR_ID_TO_CODE = {}
CONDUCTOR_CODE_TO_ID = {}


def load_conductor_model():
    """Load the fine‑tuned DistilBERT model for the Conductor."""
    global CONDUCTOR_TOKENIZER, CONDUCTOR_MODEL, CONDUCTOR_LOADED
    global CONDUCTOR_ID_TO_CODE, CONDUCTOR_CODE_TO_ID

    try:
        print(f"🔄 Loading Conductor model from {CONDUCTOR_MODEL_PATH}...")
        CONDUCTOR_TOKENIZER = AutoTokenizer.from_pretrained(CONDUCTOR_MODEL_PATH)
        CONDUCTOR_MODEL = AutoModelForSequenceClassification.from_pretrained(CONDUCTOR_MODEL_PATH)
        CONDUCTOR_MODEL.to(CONDUCTOR_DEVICE)
        CONDUCTOR_MODEL.eval()

        # Load mappings
        import json
        import os
        with open(os.path.join(CONDUCTOR_MODEL_PATH, "id_to_code.json"), "r") as f:
            CONDUCTOR_ID_TO_CODE = json.load(f)
        with open(os.path.join(CONDUCTOR_MODEL_PATH, "code_to_id.json"), "r") as f:
            CONDUCTOR_CODE_TO_ID = json.load(f)

        CONDUCTOR_LOADED = True
        print(f"✅ Conductor model loaded from {CONDUCTOR_MODEL_PATH}")
        return True
    except Exception as e:
        print(f"⚠️ Could not load Conductor model: {e}")
        CONDUCTOR_LOADED = False
        return False


def conductor_predict(context_text):
    """
    Use DistilBERT to predict the best role code for the given context.
    Returns the 2‑character role code (greedy argmax).
    """
    if not CONDUCTOR_LOADED or CONDUCTOR_MODEL is None:
        return None

    inputs = CONDUCTOR_TOKENIZER(
        context_text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    )
    inputs = {k: v.to(CONDUCTOR_DEVICE) for k, v in inputs.items()}

    with torch.no_grad():
        logits = CONDUCTOR_MODEL(**inputs).logits

    predicted_id = logits.argmax().item()
    predicted_id_str = str(predicted_id)
    if predicted_id_str in CONDUCTOR_ID_TO_CODE:
        return CONDUCTOR_ID_TO_CODE[predicted_id_str]
    return None


def conductor_predict_probs(context_text):
    """
    Use DistilBERT to predict the full probability distribution over all roles.
    Returns a dict of {role_code: probability}
    """
    if not CONDUCTOR_LOADED or CONDUCTOR_MODEL is None:
        return None

    inputs = CONDUCTOR_TOKENIZER(
        context_text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    )
    inputs = {k: v.to(CONDUCTOR_DEVICE) for k, v in inputs.items()}

    with torch.no_grad():
        logits = CONDUCTOR_MODEL(**inputs).logits

    # Apply softmax to get probabilities
    probs = torch.nn.functional.softmax(logits, dim=-1)
    probs = probs.squeeze().tolist()

    # Map to role codes
    result = {}
    for idx, prob in enumerate(probs):
        idx_str = str(idx)
        if idx_str in CONDUCTOR_ID_TO_CODE:
            code = CONDUCTOR_ID_TO_CODE[idx_str]
            result[code] = prob

    return result


# ============================================================
# 2. DeepSeek Client (for Runner and Sage)
# ============================================================

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",
    timeout=60.0
)

DEFAULT_LLM_TIMEOUT = 60
MAX_RETRIES = 3


def call_deepseek(system_prompt, user_prompt, temperature=0.3, timeout=None):
    """Call DeepSeek API for the Runner and Sage."""
    if timeout is None:
        timeout = DEFAULT_LLM_TIMEOUT

    def _call():
        return client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature
        )

    for attempt in range(MAX_RETRIES):
        try:
            response = _call()
            content = response.choices[0].message.content
            if content and content.strip():
                return content
        except Exception as e:
            print(f"⚠️ DeepSeek error (attempt {attempt+1}): {e}")
            time.sleep(1 * (attempt + 1))
    return None


# ============================================================
# 3. Unified Interface
# ============================================================

def call_llm(system_prompt, user_prompt, temperature=0.3, timeout=None, use_conductor=False):
    """
    Unified interface:
    - use_conductor=True: uses DistilBERT (if available)
    - use_conductor=False: uses DeepSeek
    """
    if use_conductor:
        # For Conductor, we don't use system/user prompts; we just take the context.
        # This is handled separately in conductor.py
        return None
    else:
        return call_deepseek(system_prompt, user_prompt, temperature, timeout)


def call_conductor(context_text):
    """Convenience function for the Conductor (greedy)."""
    return conductor_predict(context_text)


def call_conductor_probs(context_text):
    """Convenience function for the Conductor (probability distribution)."""
    return conductor_predict_probs(context_text)
