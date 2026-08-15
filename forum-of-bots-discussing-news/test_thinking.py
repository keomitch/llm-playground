# test_thinking.py
from src.llm_client import LLMClient

llm = LLMClient(provider="deepseek")
system = "You are a helpful assistant. Return JSON with a single field 'greeting'."
user = "Say hello in JSON format."
response = llm.generate(system, user, max_tokens=100, json_mode=True)
print("Response:", response)
