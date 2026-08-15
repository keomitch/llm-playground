# runner.py
from roles import get_role, get_role_prompt
from llm_client import call_llm
from punctuation import append_punctuation_guide


def run_role(role_code, history, root_question=None):
    """Run a role by its 2‑character code."""
    role = get_role(role_code)
    if not role:
        return f"[ERROR: Unknown role code '{role_code}']"

    # Get the base system prompt
    base_prompt = get_role_prompt(role_code)
    if not base_prompt:
        return f"[ERROR: No prompt for role '{role_code}']"

    # Append the punctuation guide to the base prompt
    system_prompt = append_punctuation_guide(base_prompt)

    history_text = ""
    if root_question:
        history_text += f"Original question: {root_question}\n\n"
    history_text += "Here is the conversation so far:\n"
    for entry in history[-15:]:
        role_display = entry.get("role_name", entry.get("role", "Unknown"))
        history_text += f"{role_display}: {entry['content']}\n"

    history_text += f"\nNow you ({role['name']}) speak:"

    response = call_llm(system_prompt, history_text, temperature=0.7)

    if not response or response.strip() == "":
        fallbacks = {
            "Definer": "I would set clear limits on what we mean here.",
            "Orderer": "Let me put these ideas in a logical sequence.",
            "Outliner": "I see a structure forming. Let me outline it.",
            "Framer": "I would frame this within a particular context.",
            "Simplifier": "Let me simplify what's being said.",
            "Polisher": "Let me polish the language for clarity.",
            "Synthesizer": "Let me bring these ideas together.",
            "Structurer": "Let me give this a clear structure.",
            "Organizer": "Let me arrange this neatly.",
            "Clarifier": "Let me remove the confusion.",
            "Delineator": "Let me draw the boundaries clearly.",
            "Formulator": "Let me formulate this precisely.",
            "Categorizer": "Let me put these into groups.",
            "Classifier": "Let me arrange these by type.",
            "Codifier": "Let me codify this into rules.",
            "Systematizer": "Let me create a system from these parts.",
            "Tracer": "Let me trace this idea back.",
            "Connector": "Let me connect these ideas.",
            "Weaver": "Let me weave these threads together.",
            "Extender": "Let me carry this forward.",
            "Binder": "Let me bind this idea to a concrete example.",
            "Runner": "Let me carry this meaning through.",
            "Flower": "Let this thought flow freely.",
            "Drifter": "Let this meaning drift with context.",
            "Linker": "Let me link these two things.",
            "Bridger": "Let me bridge this gap.",
            "Flipper": "Let me flip this idea.",
            "Shuffler": "Let me shuffle these words.",
            "Reframer": "Let me reframe this.",
            "Disrupter": "Let me disrupt this flow.",
            "Provoker": "Let me provoke a reaction.",
            "Twister": "Let me twist this phrase.",
            "Parodist": "Let me parody this style.",
            "Questioner": "Let me question this assumption.",
            "Imaginer": "Let me imagine an alternative.",
            "Auditor": "Let me audit this for problems.",
            "Verifier": "Let me verify this claim.",
            "Witnesser": "Let me witness what's happening.",
            "Recorder": "Let me record this.",
            "Scorer": "Let me score this idea.",
            "Detector": "Let me detect what's hidden.",
            "Uncoverer": "Let me uncover what's hidden.",
            "Distiller": "Let me distill the essence.",
            "Accountant": "Let me hold this accountable.",
            "Translator": "Let me translate this.",
            "Embodier": "Let me embody this idea.",
            "Adapter": "Let me adapt this for the listener.",
            "Anchor": "Let me anchor this in reality.",
            "Weigher": "Let me weigh this against cost.",
            "Grounder": "Let me ground this in context.",
            "Critic": "Let me critique this idea.",
            "Speaker": "Let me speak from silence.",
            "Breather": "Let me breathe life into this.",
            "Feeler": "Let me speak from feeling.",
            "Intuiter": "Let me speak from intuition.",
            "Listener": "Let me listen before speaking.",
            "Sage": "Let me synthesise this conversation."
        }
        response = fallbacks.get(role["name"], "[PAUSE] I need a moment.")

    return response


def run_sage(history, root_question=None):
    """Run the Sage role (special case)."""
    return run_role("SG", history, root_question)
