# src/conductor.py
import random
from src.roles import get_all_roles, SAGE_CODE
from src import state

def choose_next_role(history, turn_count):
    # If we're at the end, choose Sage
    if turn_count >= state.max_turns - 1:
        return (SAGE_CODE, "End of conversation", [])

    # Simple strategy: alternate between questioners and analysts
    used_roles = [entry.get("role_code", "") for entry in history[-3:]]

    all_roles = get_all_roles()
    available = [r for r in all_roles if r["code"] not in used_roles and r["code"] != SAGE_CODE]

    # Prioritize certain roles based on turn count
    if turn_count % 2 == 0:
        # Even turns: instinct, curious, weaver
        priority = ["IN", "CU", "WV", "DR", "FO"]
    else:
        # Odd turns: analyst, architect, sentinel, sculptor
        priority = ["AN", "AR", "SN", "SC", "SY"]

    # Try priority roles first
    for code in priority:
        for r in available:
            if r["code"] == code:
                return (code, f"Selected {r['name']}", [])

    # Fallback: random
    if available:
        chosen = random.choice(available)
        return (chosen["code"], f"Selected {chosen['name']}", [])
    else:
        return (SAGE_CODE, "End of conversation", [])
