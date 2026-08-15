# conductor.py
import json
import random
import math
import state
from roles import get_all_roles, SAGE_CODE, INQUIRER_CODE, ROLES
from llm_client import call_conductor, call_conductor_probs, load_conductor_model

# Load the conductor model if available
try:
    CONDUCTOR_LOADED = load_conductor_model()
except Exception as e:
    print(f"⚠️ Conductor model load failed: {e}")
    CONDUCTOR_LOADED = False

LLM_CACHE = {}
CACHE_MAX_SIZE = 200
ALPHA = 5  # gradient bonus for Sage (only used in LLM fallback)
MAX_ROLE_USAGE = 2  # Max times a role can be used before penalty
SAGE_DELAY_THRESHOLD = 5  # Minimum turns before Sage is allowed
INQUIRER_DELAY_THRESHOLD = 6  # Minimum turns before Inquirer is allowed
TEMPERATURE = 0.7  # Sampling temperature

# Map role codes to indices (for the classifier)
CODE_TO_ID = {code: i for i, code in enumerate(ROLES.keys())}
ID_TO_CODE = {i: code for code, i in CODE_TO_ID.items()}


def _build_context(history):
    """Build the context string for the Conductor."""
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


def _sample_from_distribution(probs, temperature=0.7):
    """
    Sample a role from a probability distribution with temperature.
    Returns the chosen role code.
    """
    if not probs:
        return None

    codes = list(probs.keys())
    prob_values = list(probs.values())

    # Apply temperature
    if temperature > 0:
        adjusted = [p ** (1.0 / temperature) for p in prob_values]
        total = sum(adjusted)
        if total > 0:
            prob_values = [p / total for p in adjusted]
        else:
            # If total is zero, use uniform distribution
            prob_values = [1.0 / len(codes) for _ in codes]

    # Sample
    chosen = random.choices(codes, weights=prob_values, k=1)[0]
    return chosen


def choose_next_role(history, turn_count):
    """Choose the next role using DistilBERT probability sampling."""
    # Build cache key
    context = _build_context(history)
    key = f"{context}|turn:{turn_count}"
    cache_key = hash(key)

    if cache_key in LLM_CACHE:
        print(f"⚡ Cache hit: {cache_key}")
        return LLM_CACHE[cache_key]

    # --- Get role usage statistics ---
    usage = _get_role_usage(history)

    # --- Try DistilBERT first ---
    if CONDUCTOR_LOADED:
        try:
            # Get probability distribution over all roles
            probs = call_conductor_probs(context)
            if not probs:
                raise Exception("No probabilities from DistilBERT")

            # --- Apply frequency penalty (mask out overused roles) ---
            masked_probs = {}
            for code, prob in probs.items():
                if usage.get(code, 0) >= MAX_ROLE_USAGE:
                    # Skip overused roles
                    continue
                masked_probs[code] = prob

            # If all roles are masked, fallback to the least used role
            if not masked_probs:
                print("⚠️ All roles overused. Falling back to least used role.")
                # Find the least used role (excluding Sage if too early)
                least_used = min(usage.keys(), key=lambda k: usage.get(k, 0))
                if least_used:
                    # If Sage is least used but too early, pick the next
                    if least_used == SAGE_CODE and turn_count < SAGE_DELAY_THRESHOLD:
                        # Find the next least used
                        sorted_roles = sorted(usage.keys(), key=lambda k: usage.get(k, 0))
                        for code in sorted_roles:
                            if code != SAGE_CODE:
                                least_used = code
                                break
                    masked_probs[least_used] = 1.0
                else:
                    masked_probs["QS"] = 1.0

            # --- Apply Sage delay (mask out Sage if too early) ---
            if turn_count < SAGE_DELAY_THRESHOLD and SAGE_CODE in masked_probs:
                del masked_probs[SAGE_CODE]

            # --- Apply Inquirer delay (mask out Inquirer if too early) ---
            if turn_count < INQUIRER_DELAY_THRESHOLD and INQUIRER_CODE in masked_probs:
                del masked_probs[INQUIRER_CODE]

            # --- Normalise the masked probabilities ---
            total = sum(masked_probs.values())
            if total == 0:
                # Fallback: use the original distribution
                masked_probs = probs
                # Remove Sage if too early
                if turn_count < SAGE_DELAY_THRESHOLD and SAGE_CODE in masked_probs:
                    del masked_probs[SAGE_CODE]
                # Remove Inquirer if too early
                if turn_count < INQUIRER_DELAY_THRESHOLD and INQUIRER_CODE in masked_probs:
                    del masked_probs[INQUIRER_CODE]
                total = sum(masked_probs.values())
                if total == 0:
                    masked_probs = {"QS": 1.0}
                    total = 1.0

            # Normalise
            for code in masked_probs:
                masked_probs[code] /= total

            # --- Sample from the distribution with temperature ---
            chosen = _sample_from_distribution(masked_probs, TEMPERATURE)

            print(f"🤖 DistilBERT sampled: {chosen} (probs: {len(masked_probs)} roles, usage: {usage.get(chosen, 0)})")
            result = (chosen, f"DistilBERT: {chosen}", [])
            LLM_CACHE[cache_key] = result
            return result

        except Exception as e:
            print(f"⚠️ DistilBERT sampling failed: {e}")

    # --- Fallback: use LLM (DeepSeek) ---
    print("⚠️ DistilBERT not available. Falling back to LLM.")
    from conductor_llm import choose_next_role as llm_choose
    result = llm_choose(history, turn_count)
    LLM_CACHE[cache_key] = result
    if len(LLM_CACHE) > CACHE_MAX_SIZE:
        oldest = list(LLM_CACHE.keys())[0]
        del LLM_CACHE[oldest]
    return result


def set_sage_delay(threshold):
    """Set the minimum number of turns before Sage can be chosen."""
    global SAGE_DELAY_THRESHOLD
    SAGE_DELAY_THRESHOLD = threshold
    print(f"📌 Sage delay set to {threshold} turns")


def set_inquirer_delay(threshold):
    """Set the minimum number of turns before Inquirer can be chosen."""
    global INQUIRER_DELAY_THRESHOLD
    INQUIRER_DELAY_THRESHOLD = threshold
    print(f"📌 Inquirer delay set to {threshold} turns")


def set_max_role_usage(limit):
    """Set the maximum number of times a role can be used before penalty."""
    global MAX_ROLE_USAGE
    MAX_ROLE_USAGE = limit
    print(f"📌 Max role usage set to {limit}")


def set_temperature(temp):
    """Set the sampling temperature."""
    global TEMPERATURE
    TEMPERATURE = temp
    print(f"📌 Temperature set to {temp}")
