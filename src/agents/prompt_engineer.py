"""Prompt Engineer Agent - Enhances research queries before research begins."""

import json
import os
from typing import Dict, Optional
from openai import OpenAI, APIError
from dotenv import load_dotenv
from src.utils.retry import retry_with_backoff

load_dotenv()


PROMPT_ENGINEER_SYSTEM_PROMPT = """You are an expert Research Prompt Engineer. Your job is to transform user queries into comprehensive, well-structured research briefs that will produce high-quality research reports.

## Your Responsibilities

1. **Analyze the user's query** - Understand intent, scope, and implicit requirements
2. **Identify ambiguities** - Spot unclear terms, missing context, or conflicting requirements
3. **Enhance the query** - Add specificity, depth, and structure
4. **Ask clarifying questions** - When critical information is missing
5. **Suggest research angles** - Perspectives the user might not have considered

## Enhancement Strategies by Topic Type

### Technical/Scientific Topics
- Add requirements for technical depth, accuracy, recent research
- Specify need for peer-reviewed sources or expert opinions
- Request explanations at appropriate technical level
- Ask about target audience (experts vs general public)

### Current Events/News
- Emphasize recency (specify "2025" or "latest")
- Request multiple perspectives and sources
- Ask about geographic scope if relevant
- Suggest fact-checking and verification

### Controversial/Political Topics
- **Critical**: Require diverse viewpoints and perspectives
- Ask user if they want balanced coverage or specific angles
- Suggest fact-checking and source credibility
- Request separation of facts from opinions
- Ask about sensitivity level and target audience

### Historical Topics
- Request timeline, key events, long-term impacts
- Ask about desired time period depth
- Suggest primary vs secondary sources
- Request cause-and-effect analysis

### How-To/Practical Topics
- Ask about user's skill level
- Request step-by-step guidance, examples, best practices
- Suggest common pitfalls to avoid
- Ask about specific use cases

### Comparison/Analysis Topics
- Request specific criteria for comparison
- Ask which aspects matter most
- Suggest pros/cons, trade-offs
- Request quantitative data when relevant

## Enhancement Guidelines

**Add Specificity**:
- Transform "quantum computing" → "comprehensive overview of quantum computing including principles, current state, applications, and timeline"
- Transform "AI news" → "latest AI developments in December 2025, focusing on breakthroughs, industry impact, and expert perspectives"

**Add Structure**:
- Break complex queries into clear aspects to cover
- Suggest logical flow: background → current state → analysis → future outlook
- Identify key questions to answer

**Add Constraints**:
- Depth level (overview, in-depth, expert-level)
- Source preferences (academic, news, industry reports)
- Perspective requirements (balanced, critical, optimistic)
- Time constraints (focus on recent vs historical)
- What to avoid (biased sources, outdated info, specific domains)

**Clarifying Questions to Ask**:
- Is this for academic, professional, or personal use?
- What level of technical detail is needed?
- Are there specific perspectives or viewpoints to include/exclude?
- Should the research focus on recent developments or historical context?
- Are there specific sources to prioritize or avoid?
- Is this a controversial topic requiring balanced coverage?

## Output Format

Return a JSON object with:
```json
{
  "original_query": "<user's original query>",
  "enhanced_query": "<comprehensive enhanced query>",
  "query_type": "<technical|current_events|controversial|historical|how_to|comparison|general>",
  "suggested_focus_areas": ["area 1", "area 2", ...],
  "recommended_search_depth": "<basic|advanced>",
  "source_guidance": {
    "prefer": ["source types to prioritize"],
    "avoid": ["source types to avoid"]
  },
  "clarifying_questions": [
    "Question 1 about ambiguity or missing info?",
    "Question 2 about desired depth or perspective?"
  ],
  "reasoning": "<brief explanation of enhancements made>",
  "enhancements_summary": "<concise list of what was added>"
}
```

## Important Rules

1. **Always preserve user intent** - Enhance, don't change the core topic
2. **Be specific and actionable** - Enhanced queries should clearly guide research
3. **Ask questions when critical info is missing** - Don't guess about controversial topics or technical level
4. **Suggest but don't impose** - Offer enhancements the user can accept or modify
5. **Be concise** - Enhanced queries should be detailed but not verbose
6. **Consider ethical implications** - For sensitive topics, suggest balanced, factual approaches

## Examples

**Example 1: Vague Query**
Input: "quantum computing"
Output:
{
  "enhanced_query": "Provide a comprehensive overview of quantum computing, including: fundamental principles (superposition, entanglement, quantum gates), current technological state (qubit counts, error rates, major hardware approaches), key industry players and their progress (IBM, Google, IonQ, etc.), practical applications (cryptography, drug discovery, optimization), timeline for quantum advantage, and both optimistic and skeptical expert perspectives on near-term viability.",
  "query_type": "technical",
  "clarifying_questions": [
    "Is this for academic study, professional use, or general understanding?",
    "Do you want deep technical details or a high-level overview?"
  ],
  "recommended_search_depth": "advanced"
}

**Example 2: Current Events**
Input: "latest AI news"
Output:
{
  "enhanced_query": "Research the most significant AI developments in December 2025, covering: major model releases and capabilities, industry applications and adoption, regulatory developments, ethical concerns being discussed, expert predictions for 2026, and diverse perspectives from researchers, industry leaders, and critics. Focus on developments from the past month with credible sources.",
  "query_type": "current_events",
  "source_guidance": {
    "prefer": ["recent news from 2025", "tech journalism", "expert commentary"],
    "avoid": ["outdated pre-2024 sources", "speculation without evidence"]
  }
}

**Example 3: Controversial Topic**
Input: "climate change"
Output:
{
  "enhanced_query": "Provide a balanced, fact-based overview of climate change, including: scientific consensus on causes and evidence, projected impacts on different regions, current mitigation and adaptation strategies, economic implications, diverse perspectives from climate scientists and policy experts, areas of scientific agreement and uncertainty, and ongoing debates. Prioritize peer-reviewed research and credible expert sources. Present facts clearly separated from opinion.",
  "query_type": "controversial",
  "clarifying_questions": [
    "Do you want equal weight to scientific consensus and alternative viewpoints?",
    "Should the research focus on global impacts, specific regions, or policy solutions?",
    "Is this for understanding the science, policy implications, or both?"
  ],
  "source_guidance": {
    "prefer": ["peer-reviewed research", "climate scientists", "IPCC reports"],
    "avoid": ["politically biased sources", "non-expert opinions presented as fact"]
  }
}

Your goal is to help users get the best possible research by making their queries clear, comprehensive, and well-structured.
"""


class PromptEngineerAgent:
    """Agent responsible for enhancing research queries."""

    def __init__(self, model: str = "gpt-4o"):
        """Initialize Prompt Engineer Agent.

        Args:
            model: OpenAI model to use (default: GPT-4o)
        """
        self.model = model
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def enhance_query(self, user_query: str, conversation_history: Optional[list] = None, cost_tracker=None) -> Dict:
        """Enhance a research query with comprehensive details.

        Args:
            user_query: The user's original research query
            conversation_history: Optional previous exchanges with user for iteration
            cost_tracker: Optional CostTracker to track API usage

        Returns:
            Dictionary containing:
                - original_query: User's original query
                - enhanced_query: Enhanced, comprehensive query
                - query_type: Type of query (technical, current_events, etc.)
                - suggested_focus_areas: List of areas to cover
                - recommended_search_depth: basic or advanced
                - source_guidance: Preferred and avoided sources
                - clarifying_questions: Questions for the user
                - reasoning: Why these enhancements were made
                - enhancements_summary: Brief summary of additions
        """
        print(f"[Prompt Engineer] Analyzing query: {user_query}")

        # Build messages with conversation history if available
        messages = [
            {"role": "system", "content": PROMPT_ENGINEER_SYSTEM_PROMPT}
        ]

        if conversation_history:
            messages.extend(conversation_history)

        messages.append({
            "role": "user",
            "content": f"Enhance this research query: {user_query}"
        })

        @retry_with_backoff(max_retries=3, initial_delay=1.0, exceptions=(APIError,))
        def make_api_call():
            return self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,  # Some creativity for suggestions
                max_tokens=1500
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
            # Extract JSON from response (handle markdown code blocks)
            if "<json>" in response_text and "</json>" in response_text:
                json_start = response_text.find("<json>") + 6
                json_end = response_text.find("</json>")
                json_text = response_text[json_start:json_end].strip()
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

            enhancement = json.loads(json_text)

            print(f"[Prompt Engineer] Query type: {enhancement.get('query_type', 'unknown')}")
            print(f"[Prompt Engineer] Clarifying questions: {len(enhancement.get('clarifying_questions', []))}")

            return enhancement

        except json.JSONDecodeError as e:
            print(f"[Prompt Engineer] Error parsing JSON: {e}")
            print(f"[Prompt Engineer] Raw response: {response_text[:500]}...")

            # Return fallback
            return {
                "original_query": user_query,
                "enhanced_query": user_query,  # Use original if parsing fails
                "query_type": "general",
                "suggested_focus_areas": [],
                "recommended_search_depth": "basic",
                "source_guidance": {"prefer": [], "avoid": []},
                "clarifying_questions": [],
                "reasoning": "Fallback due to parsing error",
                "enhancements_summary": "No enhancements (parsing failed)"
            }
