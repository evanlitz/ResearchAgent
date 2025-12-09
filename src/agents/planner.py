"""Planner Agent - Creates research plans and search queries."""

import json
import os
from typing import Dict
from anthropic import Anthropic
from dotenv import load_dotenv
from src.utils.prompts import PLANNER_SYSTEM_PROMPT, get_planner_prompt

load_dotenv()


class PlannerAgent:
    """Agent responsible for creating research plans."""

    def __init__(self, model: str = "claude-3-haiku-20240307"):
        """Initialize Planner Agent.

        Args:
            model: Claude model to use (default: Claude 3 Haiku - only model available with your API tier)
        """
        self.model = model
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def create_plan(self, topic: str) -> Dict:
        """Create a research plan for the given topic.

        Args:
            topic: Research topic or question

        Returns:
            Dictionary containing:
                - outline: List of topics to cover
                - search_queries: List of search queries
                - rationale: Explanation of planning approach
        """
        print(f"[Planner] Creating research plan for: {topic}")

        user_prompt = get_planner_prompt(topic)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=PLANNER_SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        # Extract the JSON from response
        response_text = response.content[0].text

        # Try to parse JSON from the response
        try:
            # Find JSON in the response (might be wrapped in various tags)
            # Check for <json> tags first (Claude Haiku sometimes uses these)
            if "<json>" in response_text and "</json>" in response_text:
                json_start = response_text.find("<json>") + 6
                json_end = response_text.find("</json>")
                json_text = response_text[json_start:json_end].strip()
            # Check for markdown code blocks
            elif "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_text = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                json_text = response_text[json_start:json_end].strip()
            else:
                json_text = response_text.strip()

            plan = json.loads(json_text)

            print(f"[Planner] Plan created with {len(plan.get('search_queries', []))} search queries")
            print(f"[Planner] Outline topics: {len(plan.get('outline', []))}")

            return plan

        except json.JSONDecodeError as e:
            print(f"[Planner] Error parsing JSON: {e}")
            print(f"[Planner] Raw response: {response_text}")

            # Fallback: create a basic plan
            return {
                "outline": [
                    "Overview and fundamentals",
                    "Current state and recent developments",
                    "Key facts and statistics",
                    "Future outlook and implications"
                ],
                "search_queries": [
                    f"{topic} overview",
                    f"{topic} latest news 2025",
                    f"{topic} statistics and facts"
                ],
                "rationale": "Fallback plan due to parsing error"
            }
