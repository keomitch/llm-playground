# sage.py
from bot_prompts import SAGE_PROMPT
from llm_client import call_llm

def run_sage(history, root_question=None):
    if not history:
        return "No conversation to summarize."

    history_text = ""
    if root_question:
        history_text += f"Original Question: {root_question}\n\n"
    history_text += "Full Conversation:\n"
    for entry in history:
        history_text += f"{entry['role']}: {entry['content']}\n"

    user_prompt = history_text + "\n\nProvide a structured summary of this conversation."

    response = call_llm(SAGE_PROMPT, user_prompt, temperature=0.3)

    if not response or response.strip() == "":
        return "The Sage was unable to generate a summary."

    return response.strip()
