"""API key validation utilities."""

import os
import sys
from typing import List, Tuple


def validate_api_keys() -> Tuple[bool, List[str]]:
    """Validate that all required API keys are present.

    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []

    # Required: Anthropic API
    if not os.getenv("ANTHROPIC_API_KEY"):
        errors.append("ANTHROPIC_API_KEY not found in environment")

    # Required: OpenAI API
    if not os.getenv("OPENAI_API_KEY"):
        errors.append("OPENAI_API_KEY not found in environment")

    # Required: At least one search engine
    has_brave = bool(os.getenv("BRAVE_API_KEY"))
    has_tavily = bool(os.getenv("TAVILY_API_KEY"))

    if not (has_brave or has_tavily):
        errors.append("At least one search engine API key required (BRAVE_API_KEY or TAVILY_API_KEY)")

    return len(errors) == 0, errors


def check_api_keys_or_exit():
    """Check API keys and exit with error message if any are missing."""
    is_valid, errors = validate_api_keys()

    if not is_valid:
        print("\n" + "="*80)
        print("ERROR: Missing Required API Keys")
        print("="*80 + "\n")

        for error in errors:
            print(f"  - {error}")

        print("\nPlease add the missing API keys to your .env file.")
        print("See .env.example for the required format.\n")
        print("="*80 + "\n")

        sys.exit(1)
