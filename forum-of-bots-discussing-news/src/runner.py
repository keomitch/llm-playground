# src/runner.py
from src.roles import get_role
from src.llm_client import LLMClient
from src.config import LLM_PROVIDER

def run_role(role_code, history, root_question=None):
    role = get_role(role_code)
    if not role:
        return f"[ERROR: Unknown role {role_code}]"

    history_text = ""
    if root_question:
        history_text += f"Original question: {root_question}\n\n"
    history_text += "Conversation so far:\n"
    for entry in history[-15:]:
        history_text += f"{entry.get('role_name', entry.get('role', ''))}: {entry['content']}\n"

    system_prompt = f"""You are {role['name']}. {role['description']}
Speak naturally in first person. Don't use bullet points.
Keep your response concise (2-4 sentences)."""

    llm = LLMClient(provider=LLM_PROVIDER)
    response = llm.generate(system_prompt, history_text + f"\nNow {role['name']} speak:")

    if not response or response.strip() == "":
        fallbacks = {
            "Questioner": "I wonder if we're asking the right question.",
            "Analyst": "Let me break this down carefully.",
            "Synthesizer": "I see how these ideas connect.",
            "Weaver": "This reminds me of something else.",
            "Instinct": "My first reaction is...",
            "Architect": "I see a structure here.",
            "Sentinel": "I'm not convinced about that assumption.",
            "Curious": "What if we looked at it differently?",
            "Dreamer": "Imagine if things were different.",
            "Fool": "What if we just did the opposite?",
            "Sculptor": "Let me phrase that more clearly.",
            "Sage": "Let me synthesise this conversation."
        }
        return fallbacks.get(role['name'], "I need a moment to think.")

    return response.strip()

def run_sage(history, root_question=None):
    return run_role("SG", history, root_question)
