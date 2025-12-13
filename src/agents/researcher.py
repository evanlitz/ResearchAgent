"""Researcher Agent - Conducts web research using search and scraping tools."""

import json
import os
from typing import Dict, List, Optional
from anthropic import Anthropic, APIError
from dotenv import load_dotenv
from src.utils.prompts import RESEARCHER_SYSTEM_PROMPT, get_researcher_prompt, get_revision_prompt
from src.utils.brave_search import brave_search
from src.utils.tavily_search import tavily_search
from src.utils.web_scraper import scrape_webpage
from src.utils.retry import retry_with_backoff

load_dotenv()


class ResearcherAgent:
    """Agent responsible for conducting web research."""

    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        """Initialize Researcher Agent.

        Args:
            model: Claude model to use (default: Claude Sonnet 4 - optimized for agentic workflows)
        """
        self.model = model
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.min_searches = int(os.getenv("MIN_SEARCHES", "3"))
        self.max_searches = int(os.getenv("MAX_SEARCHES", "7"))

    def _create_tools(self) -> List[Dict]:
        """Create tool definitions for the agent.

        Returns:
            List of tool definition dictionaries
        """
        return [
            {
                "name": "brave_search",
                "description": "Search the web using Brave Search API. Returns titles, URLs, and descriptions of search results. Use this to find information on any topic.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query string"
                        },
                        "count": {
                            "type": "integer",
                            "description": "Number of results to return (default: 10, max: 20)",
                            "default": 10
                        },
                        "freshness": {
                            "type": "string",
                            "description": "Time filter for results. Options: 'pd' (past day), 'pw' (past week), 'pm' (past month), 'py' (past year). Omit for no time filter.",
                            "enum": ["pd", "pw", "pm", "py"]
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "tavily_search",
                "description": "Search the web using Tavily API (AI-optimized for research). Provides higher quality results with AI-generated summaries. Best for in-depth research topics. Returns answer summary + detailed results.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query string"
                        },
                        "search_depth": {
                            "type": "string",
                            "description": "Search depth: 'basic' (faster) or 'advanced' (more thorough research)",
                            "enum": ["basic", "advanced"],
                            "default": "basic"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Number of results to return (default: 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "scrape_webpage",
                "description": "Scrape and extract text content from a specific URL. Use this when you need full article content beyond search snippets.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL to scrape"
                        },
                        "max_length": {
                            "type": "integer",
                            "description": "Maximum length of text to extract (default: 10000 characters)",
                            "default": 10000
                        }
                    },
                    "required": ["url"]
                }
            }
        ]

    def _execute_tool(self, tool_name: str, tool_input: Dict, search_count: int = 0) -> str:
        """Execute a tool and return its result.

        Args:
            tool_name: Name of the tool to execute
            tool_input: Input parameters for the tool
            search_count: Current search count for progress display

        Returns:
            Tool execution result as string
        """
        if tool_name == "brave_search":
            print(f"  - Search {search_count}/{self.max_searches}: \"{tool_input.get('query')}\"")
            return brave_search(**tool_input)
        elif tool_name == "tavily_search":
            print(f"  - Search {search_count}/{self.max_searches}: \"{tool_input.get('query')}\"")
            return tavily_search(**tool_input)
        elif tool_name == "scrape_webpage":
            url = tool_input.get('url', '')
            # Shorten URL for display
            display_url = url[:60] + '...' if len(url) > 60 else url
            print(f"  - Scraping: {display_url}")
            return scrape_webpage(**tool_input)
        else:
            return f"Unknown tool: {tool_name}"

    def conduct_research(self, topic: str, plan: Dict, is_revision: bool = False, original_research: Optional[Dict] = None, reviewer_feedback: Optional[Dict] = None, cost_tracker=None) -> Dict:
        """Conduct research on the given topic.

        Args:
            topic: Research topic
            plan: Research plan from Planner agent
            is_revision: Whether this is a revision iteration
            original_research: Original research (if revision)
            reviewer_feedback: Reviewer feedback (if revision)
            cost_tracker: Optional CostTracker to track API usage

        Returns:
            Dictionary containing:
                - report: Research report text
                - sources_used: List of sources
                - queries_executed: List of queries
                - scrapes_performed: List of URLs scraped
        """
        if is_revision:
            user_prompt = get_revision_prompt(original_research, reviewer_feedback)
        else:
            user_prompt = get_researcher_prompt(topic, plan)

        messages = [{"role": "user", "content": user_prompt}]
        tools = self._create_tools()

        search_count = 0
        response_text = ""  # Initialize to avoid UnboundLocalError

        # Agentic loop with tool use
        while True:
            @retry_with_backoff(max_retries=3, initial_delay=1.0, exceptions=(APIError,))
            def make_api_call():
                return self.client.messages.create(
                    model=self.model,
                    max_tokens=4000,
                    system=RESEARCHER_SYSTEM_PROMPT,
                    messages=messages,
                    tools=tools
                )

            response = make_api_call()

            # Track usage
            if cost_tracker and hasattr(response, 'usage'):
                cost_tracker.add_usage(
                    model=self.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens
                )

            # Check stop reason
            if response.stop_reason == "end_turn":
                # Extract final response
                for block in response.content:
                    if hasattr(block, 'text'):
                        response_text = block.text
                        break
                break

            elif response.stop_reason == "tool_use":
                # Process tool calls
                assistant_message = {"role": "assistant", "content": response.content}
                messages.append(assistant_message)

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input

                        # Enforce search limits for both search tools
                        if tool_name in ["brave_search", "tavily_search"]:
                            search_count += 1
                            if search_count > self.max_searches:
                                result = f"Search limit reached ({self.max_searches} searches). Please synthesize your findings."
                            else:
                                result = self._execute_tool(tool_name, tool_input, search_count)
                        else:
                            result = self._execute_tool(tool_name, tool_input, search_count)

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })

                messages.append({"role": "user", "content": tool_results})

            else:
                # Unexpected stop reason
                print(f"  - Warning: Unexpected stop reason: {response.stop_reason}")
                # Try to extract any text content
                for block in response.content:
                    if hasattr(block, 'text'):
                        response_text = block.text
                        break
                break

        # Parse the final JSON response
        if not response_text:
            print("  - Error: No response text received")
            return {
                "report": "Error: No response generated",
                "sources_used": [],
                "queries_executed": [],
                "scrapes_performed": []
            }

        try:
            # Extract JSON from response (handle various wrapping formats)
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

            research_result = json.loads(json_text)
            return research_result

        except json.JSONDecodeError as e:
            print(f"  - Error parsing response: {e}")
            print(f"  - Raw response: {response_text[:500]}...")

            # Return fallback
            return {
                "report": response_text,
                "sources_used": [],
                "queries_executed": [],
                "scrapes_performed": []
            }
