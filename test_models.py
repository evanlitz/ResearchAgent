"""Test to find the correct Claude model names."""

from anthropic import Anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Try different model names
models_to_try = [
    "claude-3-haiku-20240307",
    "claude-3-sonnet-20240229",
    "claude-3-opus-20240229",
    "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20241022",
    "claude-sonnet-4-20241022",
]

print("Testing available Claude models...\n")

for model in models_to_try:
    try:
        response = client.messages.create(
            model=model,
            max_tokens=100,
            messages=[{"role": "user", "content": "Say hello"}]
        )
        print(f"[OK] {model} - WORKS!")
        # Don't break - test all models
    except Exception as e:
        if "not_found" in str(e):
            print(f"[X] {model} - Not found")
        else:
            print(f"[X] {model} - Error: {str(e)[:100]}")
