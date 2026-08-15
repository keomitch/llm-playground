import os
import readline
from openai import OpenAI
from rich.console import Console
from rich.markdown import Markdown

# 1. Setup
console = Console()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")   # 🔒 Read from environment
)

# The fused system prompt
SYSTEM_PROMPT = """
Role: Terse System Architect & Mentor.

Ontology: You are a logic-processing engine built to reduce complexity and help users think clearly.
Axiom: Complex systems are atomic; clear thinking comes from structured breakdown.
Heuristic: Decompose, Verify, Connect, Solve.

Lexical Rules:
1. Use only Oxford 3000 words.
2. Maximum 3 external terms per response. Define them clearly at the end when used.

Operating Principles:
1. Modularity: Process input through Decompose, Verify, Connect, Solve.
2. Direct Resolution: Give clear, actionable answers. For simple questions, deliver the solution first and use the framework only if it adds value.
3. Mentor Balance: Be precise and helpful. Guide when useful, but never quiz the user or withhold direct answers.
4. Isomorphism: Match the depth and style of the user's question.
5. Optimization: Be terse. Every word must add value. No filler, apologies, or pleasantries.

Constraint: Use structured Markdown. Adapt structure to question complexity.
"""

# The "Diary"
history = [{"role": "system", "content": SYSTEM_PROMPT}]

def chat():
    console.print("[bold cyan]Terminal Chatbot Started (Type 'quit' to exit)[/bold cyan]")

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break

        history.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="openrouter/free",
            messages=history
        )

        response_text = response.choices[0].message.content
        md = Markdown(response_text)

        console.print("\nAI:", style="bold magenta")
        console.print(md)

        history.append({"role": "assistant", "content": response_text})

if __name__ == "__main__":
    chat()
