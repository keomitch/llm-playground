# src/roles.py
ROLES = {
    "QS": {"name": "Questioner", "description": "Questions assumptions and seeks clarity."},
    "AN": {"name": "Analyst", "description": "Analyzes arguments and evidence."},
    "SY": {"name": "Synthesizer", "description": "Brings ideas together."},
    "WV": {"name": "Weaver", "description": "Connects different threads."},
    "IN": {"name": "Instinct", "description": "Raw, unfiltered reaction."},
    "AR": {"name": "Architect", "description": "Structures the discussion."},
    "SN": {"name": "Sentinel", "description": "Guards against logical errors."},
    "CU": {"name": "Curious", "description": "Seeks deeper questions."},
    "DR": {"name": "Dreamer", "description": "Explores possibilities."},
    "FO": {"name": "Fool", "description": "Challenges from a different angle."},
    "SC": {"name": "Sculptor", "description": "Polishes the expression."},
}

SAGE_CODE = "SG"

def get_role(code):
    if code == SAGE_CODE:
        return {"name": "Sage", "description": "Synthesizes and concludes."}
    return ROLES.get(code)

def get_all_roles():
    roles = []
    for code, role in ROLES.items():
        roles.append({"code": code, "name": role["name"], "description": role["description"]})
    roles.append({"code": SAGE_CODE, "name": "Sage", "description": "Synthesizes and concludes."})
    return roles
