import os
from openai import OpenAI
from rich.console import Console
from rich.markdown import Markdown
from rich.live import Live

console = Console()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")   # 🔒 Read from environment
)

# 1. Ask the question
response = client.chat.completions.create(
    model="openrouter/free",
    messages=[{"role": "user", "content": """
Explain the Second Law of Thermodynamics using a bulleted list and code.
"""
    }],
)

# 2. Extract the raw text
raw_text = response.choices[0].message.content

# 3. Create a Markdown object
md = Markdown(raw_text)

# 4. Render it beautifully
console.print("--- AI RESPONSE ---", style="bold magenta")
console.print(md)
