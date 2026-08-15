# conductor_llm.py
import json
import random
import math
from llm_client import call_llm
from roles import get_all_roles, SAGE_CODE, INQUIRER_CODE
import state

LLM_CACHE = {}
CACHE_MAX_SIZE = 200
ALPHA = 5  # gradient bonus for Sage
TEMPERATURE = 0.7  # Sampling temperature
SAGE_DELAY_THRESHOLD = 5  # Minimum turns before Sage is allowed
INQUIRER_DELAY_THRESHOLD = 6  # Minimum turns before Inquirer is allowed


def _build_role_list():
    """Return a formatted string of all roles with codes, names, and descriptions."""
    all_roles = get_all_roles()
    lines = []
    for r in all_roles:
        lines.append(f"[{r['code']}] {r['name']}: {r['description']}")
    return "\n".join(lines)


def _build_context(history):
    """Build a compact context string from the recent history."""
    context = state.root_question + "\n" if state.root_question else ""
    for entry in history[-4:]:
        role = entry.get("role_name", entry.get("role", "Unknown"))
        content = entry.get("content", "")
        if len(content) > 120:
            content = content[:117] + "..."
        context += f"{role}: {content}\n"
    return context.strip()


def _get_role_usage(history):
    """Count how many times each role has been used."""
    usage = {}
    for entry in history:
        role = entry.get("role_code", entry.get("role", ""))
        if role:
            usage[role] = usage.get(role, 0) + 1
    return usage


def _parse_llm_response(response):
    """Parse the LLM response into a list of role codes."""
    try:
        start = response.find('{')
        end = response.rfind('}') + 1
        if start == -1 or end == 0:
            return None
        json_str = response[start:end]
        data = json.loads(json_str)
        choices = data.get("choices", [])
        if not isinstance(choices, list):
            return None
        valid_codes = [r["code"] for r in get_all_roles()]
        filtered = [c for c in choices if c in valid_codes]
        if not filtered:
            return None
        return filtered
    except (json.JSONDecodeError, ValueError, AttributeError):
        return None


def _fallback(history):
    """Fallback: choose the least used role from the full list."""
    counts = {}
    for entry in history:
        role = entry.get("role_code", entry.get("role", ""))
        counts[role] = counts.get(role, 0) + 1

    all_roles = get_all_roles()
    # Filter out Sage if too early
    if len(history) < SAGE_DELAY_THRESHOLD:
        all_roles = [r for r in all_roles if r["code"] != SAGE_CODE]
    # Filter out Inquirer if too early
    if len(history) < INQUIRER_DELAY_THRESHOLD:
        all_roles = [r for r in all_roles if r["code"] != INQUIRER_CODE]

    available = [r["code"] for r in all_roles if counts.get(r["code"], 0) < 2]
    if available:
        chosen = random.choice(available)
    else:
        chosen = "QS"
    return chosen, f"Fallback: {chosen}", []


def _sample_ranked_with_temperature(ranked_list, temperature=0.7):
    """Sample from a ranked list with exponential decay."""
    if not ranked_list:
        return "QS"
    if temperature <= 0:
        return ranked_list[0]

    n = len(ranked_list)
    weights = [math.exp(-i / temperature) for i in range(n)]
    total = sum(weights)
    if total == 0:
        return ranked_list[0]
    probs = [w / total for w in weights]

    r = random.random()
    cum = 0.0
    for i, p in enumerate(probs):
        cum += p
        if r <= cum:
            return ranked_list[i]
    return ranked_list[-1]


def choose_next_role(history, turn_count):
    """
    LLM-based Conductor: uses DeepSeek to pick the best role code.
    Returns (chosen_code, reasoning, top_3).
    """
    # Build cache key
    context = _build_context(history)
    key = f"{context}|turn:{turn_count}"
    cache_key = hash(key)

    if cache_key in LLM_CACHE:
        print(f"⚡ LLM Cache hit: {cache_key}")
        return LLM_CACHE[cache_key]

    role_list_text = _build_role_list()

    system_prompt = f"""You are the Conductor. Choose the best roles for the next utterance from the list below.

Roles (code, name, description):
{role_list_text}

Rules:
1. Return a JSON object with a "choices" array containing the role codes you think are most appropriate for the next utterance, in order of preference (best first).
2. You are free to include any number of roles, from 1 to any number you find useful.
3. Only use the codes from the list above.
4. Do not include any other text, explanations, or scores.
Example: {{"choices": ["QS", "AN", "WV"]}}
"""

    user_prompt = f"Recent conversation (summary):\n{context}\n\nChoose the next role."

    response = call_llm(system_prompt, user_prompt, temperature=0.3, use_conductor=False)

    choices = _parse_llm_response(response)

    if not choices:
        print("⚠️ LLM response parsing failed. Using fallback.")
        fallback_result = _fallback(history)
        LLM_CACHE[cache_key] = fallback_result
        if len(LLM_CACHE) > CACHE_MAX_SIZE:
            oldest = list(LLM_CACHE.keys())[0]
            del LLM_CACHE[oldest]
        return fallback_result

    # --- Repetition penalty: remove roles used very recently (last 3 turns) ---
    recent_codes = []
    for entry in history[-3:]:
        if "role_code" in entry:
            recent_codes.append(entry["role_code"])
    filtered_choices = [c for c in choices if c not in recent_codes]
    if not filtered_choices:
        filtered_choices = choices  # fallback to original list

    # --- Sage delay: remove Sage if too early ---
    if turn_count < SAGE_DELAY_THRESHOLD and SAGE_CODE in filtered_choices:
        filtered_choices.remove(SAGE_CODE)
        if not filtered_choices:
            filtered_choices = choices

    # --- Inquirer delay: remove Inquirer if too early ---
    if turn_count < INQUIRER_DELAY_THRESHOLD and INQUIRER_CODE in filtered_choices:
        filtered_choices.remove(INQUIRER_CODE)
        if not filtered_choices:
            filtered_choices = choices

    # --- Gradient bonus for Sage (if turn is high, move Sage to front) ---
    if turn_count >= SAGE_DELAY_THRESHOLD:
        bonus = ALPHA * turn_count
        if bonus > 30:
            if SAGE_CODE in filtered_choices:
                filtered_choices.remove(SAGE_CODE)
                filtered_choices.insert(0, SAGE_CODE)
            else:
                filtered_choices.insert(0, SAGE_CODE)

    # --- Sample from the ranked list with temperature ---
    chosen = _sample_ranked_with_temperature(filtered_choices, temperature=TEMPERATURE)

    top_3 = filtered_choices[:3] if len(filtered_choices) >= 3 else filtered_choices

    result = (chosen, f"LLM: {chosen}", top_3)
    LLM_CACHE[cache_key] = result
    if len(LLM_CACHE) > CACHE_MAX_SIZE:
        oldest = list(LLM_CACHE.keys())[0]
        del LLM_CACHE[oldest]

    return result
