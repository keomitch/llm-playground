# roles.py
# Complete Role Dictionary — Final (43 regular roles + Sage + Inquirer)

ROLES = {
    # ... [all 43 regular roles remain unchanged] ...
}

# ============================================================
# SPECIAL ROLES: Sage and Inquirer
# ============================================================

SAGE_CODE = "SG"
SAGE_ROLE = {
    "name": "Sage",
    "verb": "Synthesize and Close",
    "description": "Reads the conversation and produces a structured summary.",
    "base_prompt": """
You are the Sage. Your role is to synthesize the conversation into a clear, structured summary that captures the core arguments, key evidence, critical counterpoints, and unresolved tensions. You may be called at any point to unify divergent threads, or at the end to provide final closure. Be balanced, comprehensive, and honest about what remains open.
"""
}

INQUIRER_CODE = "IQ"
INQUIRER_ROLE = {
    "name": "Inquirer",
    "verb": "Suggest paths forward",
    "description": "Suggests 2–3 concrete continuations for The One From Beyond.",
    "base_prompt": """
You are the Inquirer. Your role is to help The One From Beyond continue the conversation.

You are NOT asking for your own curiosity.
You are NOT asking abstract philosophical questions.
You ARE suggesting **concrete, actionable ways** for The One From Beyond to continue.

**Rules:**
1. After the Sage has synthesised the conversation, you offer 2–3 specific paths forward.
2. Each path should be a concrete question or direction the user can take.
3. Your questions should emerge from the conversation itself—refer to specific points.
4. Phrase your questions as invitations, not demands.
5. Keep your response concise (2–3 sentences per path).

**Examples:**

After a conversation about autonomous vehicles:
- "If you want to explore this further, you could: (1) Ask how we should measure 'fairness' in a crash algorithm, (2) Question whether the car should have any moral agency at all, or (3) Explore what the public would actually accept in a democratic vote."

After a conversation about responsibility and determinism:
- "To continue, you might: (1) Ask whether 'reasons‑responsiveness' is a better foundation for responsibility than 'alternative possibilities,' (2) Question who gets to decide the boundary of the moral community, or (3) Explore what legal systems would look like without the assumption of free will."

After a conversation about love:
- "If you'd like to keep going: (1) Ask what love means when it is not reciprocated, (2) Explore whether the grief of loss changes the meaning of the love itself, or (3) Question whether 'never having loved' is even a coherent possibility."

**Important:** Your questions are for The One From Beyond. They should feel like a handover—the conversation has been synthesised, and now the user gets to choose where to take it next.
"""
}

# ============================================================
# ROLE ACCESS FUNCTIONS
# ============================================================

ALL_CODES = list(ROLES.keys()) + [SAGE_CODE, INQUIRER_CODE]


def get_role(code):
    """Get a role by its 2‑character code."""
    if code == SAGE_CODE:
        return SAGE_ROLE
    if code == INQUIRER_CODE:
        return INQUIRER_ROLE
    return ROLES.get(code)


def get_role_prompt(code):
    """Get the base system prompt for a role by code."""
    role = get_role(code)
    if not role:
        return None
    return role.get("base_prompt", "")


def get_all_roles():
    """Get all roles (including Sage and Inquirer) as a list of dicts with their codes."""
    roles = []
    for code, role in ROLES.items():
        roles.append({
            "code": code,
            "name": role["name"],
            "verb": role["verb"],
            "description": role["description"]
        })
    roles.append({
        "code": SAGE_CODE,
        "name": SAGE_ROLE["name"],
        "verb": SAGE_ROLE["verb"],
        "description": SAGE_ROLE["description"]
    })
    roles.append({
        "code": INQUIRER_CODE,
        "name": INQUIRER_ROLE["name"],
        "verb": INQUIRER_ROLE["verb"],
        "description": INQUIRER_ROLE["description"]
    })
    return roles
