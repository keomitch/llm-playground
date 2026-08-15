# src/llm_client.py
import os
import json
import re
from openai import OpenAI
from src.config import DEEPSEEK_API_KEY, MODEL_NAME

class LLMClient:
    def __init__(self, provider="deepseek"):
        self.provider = provider
        if provider == "deepseek":
            self.client = OpenAI(
                api_key=DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com/v1"
            )
            self.model = MODEL_NAME
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def generate(self, system_prompt, user_prompt, max_tokens=16000, json_mode=False):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        if json_mode:
            if "JSON" not in system_prompt and "json" not in system_prompt:
                messages[0]["content"] += "\n\nYou MUST respond with valid JSON only. No other text."

        params = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
        }

        # ★ DISABLE THINKING FOR ALL CALLS ★
        # This eliminates the hidden budget issue completely.
        params["extra_body"] = {
            "thinking": {
                "type": "disabled"
            }
        }

        try:
            response = self.client.chat.completions.create(**params)

            content = response.choices[0].message.content

            if not content:
                # Fallback: try to extract from reasoning (if present)
                reasoning = getattr(response.choices[0].message, 'reasoning_content', None)
                if reasoning:
                    print(f"🧠 Thinking (fallback): {reasoning[:100]}...")
                    json_match = re.search(r'\{.*\}|\[.*\]', reasoning, re.DOTALL)
                    if json_match:
                        content = json_match.group(0)
                        print("⚠️ Extracted JSON from thinking content")
                if not content:
                    print(f"⚠️ Empty response from LLM. Model: {self.model}")
                    raise ValueError("LLM returned empty response")

            # Clean the response
            cleaned = content.strip()
            
            # Remove markdown code fences
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r'\s*```$', '', cleaned, flags=re.IGNORECASE)
            
            # Extract JSON if present
            if json_mode:
                json_match = re.search(r'(\{.*\}|\[.*\])', cleaned, re.DOTALL)
                if json_match:
                    cleaned = json_match.group(1)
                cleaned = cleaned.strip()

            # Validate JSON if needed
            if json_mode:
                try:
                    json.loads(cleaned)
                except json.JSONDecodeError as e:
                    print(f"⚠️ Invalid JSON response: {cleaned[:200]}...")
                    raise ValueError(f"Invalid JSON: {e}")

            return cleaned

        except Exception as e:
            print(f"❌ LLM API error: {e}")
            raise
