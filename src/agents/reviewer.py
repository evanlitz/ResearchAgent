"""Reviewer Agent - Reviews and evaluates research reports."""

import json
import os
from typing import Dict, Optional
from openai import OpenAI, APIError
from dotenv import load_dotenv
from src.utils.prompts import REVIEWER_SYSTEM_PROMPT, get_reviewer_prompt
from src.utils.retry import retry_with_backoff

load_dotenv()


class ReviewerAgent:
    """Agent responsible for reviewing research quality."""

    def __init__(self, model: str = "gpt-4o"):
        """Initialize Reviewer Agent.

        Args:
            model: OpenAI model to use (default: GPT-4o)
        """
        self.model = model
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def review_research(self, topic: str, plan: Dict, research_result: Dict, cost_tracker=None) -> Dict:
        """Review a research report for quality and completeness.

        Args:
            topic: Research topic
            plan: Original research plan
            research_result: Research result from Researcher agent
            cost_tracker: Optional CostTracker to track API usage

        Returns:
            Dictionary containing:
                - quality_score: Score out of 10
                - strengths: List of strengths
                - weaknesses: List of weaknesses
                - specific_feedback: Detailed feedback
                - needs_revision: Boolean
                - revision_suggestions: List of suggestions
        """
        print(f"[Reviewer] Reviewing research for: {topic}")

        user_prompt = get_reviewer_prompt(topic, plan, research_result)

        @retry_with_backoff(max_retries=3, initial_delay=1.0, exceptions=(APIError,))
        def make_api_call():
            return self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": REVIEWER_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent evaluation
                max_tokens=2000
            )

        response = make_api_call()

        # Track usage
        if cost_tracker and hasattr(response, 'usage'):
            cost_tracker.add_usage(
                model=self.model,
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens
            )

        response_text = response.choices[0].message.content

        # Parse JSON from response
        try:
            # Extract JSON from response (handle various wrapping formats)
            # Check for <json> tags first (some models use these)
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

            review = json.loads(json_text)

            score = review.get("quality_score", 0)
            needs_revision = review.get("needs_revision", score < 7)

            print(f"[Reviewer] Quality score: {score}/10")
            print(f"[Reviewer] Needs revision: {needs_revision}")

            return review

        except json.JSONDecodeError as e:
            print(f"[Reviewer] Error parsing JSON: {e}")
            print(f"[Reviewer] Raw response: {response_text}")

            # Return fallback review
            return {
                "quality_score": 6.0,
                "strengths": ["Research was conducted"],
                "weaknesses": ["Review parsing failed"],
                "specific_feedback": f"Could not parse review. Raw feedback: {response_text[:500]}",
                "needs_revision": False,
                "revision_suggestions": []
            }
