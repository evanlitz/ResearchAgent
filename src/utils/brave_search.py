"""Brave Search API integration tool."""

import os
from typing import Dict, List, Optional
import httpx
from dotenv import load_dotenv
from src.utils.retry import retry_with_backoff

load_dotenv()


class BraveSearchTool:
    """Tool for performing web searches using Brave Search API."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize Brave Search tool.

        Args:
            api_key: Brave Search API key. If None, reads from BRAVE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("BRAVE_API_KEY")
        if not self.api_key:
            raise ValueError("BRAVE_API_KEY not found in environment variables")

        self.base_url = "https://api.search.brave.com/res/v1/web/search"
        self.headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.api_key
        }

    @retry_with_backoff(max_retries=3, initial_delay=1.0, exceptions=(httpx.HTTPError,))
    def search(
        self,
        query: str,
        count: int = 10,
        freshness: Optional[str] = None
    ) -> Dict:
        """Perform a web search using Brave Search API.

        Args:
            query: The search query string
            count: Number of results to return (default: 10, max: 20)
            freshness: Filter by time - 'pd' (past day), 'pw' (past week),
                      'pm' (past month), 'py' (past year)

        Returns:
            Dictionary containing search results with keys:
                - results: List of search result dictionaries
                - query: Original query
                - success: Boolean indicating if search succeeded
        """
        params = {
            "q": query,
            "count": min(count, 20)  # Brave max is 20
        }

        if freshness:
            params["freshness"] = freshness

        try:
            with httpx.Client() as client:
                response = client.get(
                    self.base_url,
                    headers=self.headers,
                    params=params,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                # Extract relevant information from results
                results = []
                if "web" in data and "results" in data["web"]:
                    for result in data["web"]["results"]:
                        results.append({
                            "title": result.get("title", ""),
                            "url": result.get("url", ""),
                            "description": result.get("description", ""),
                            "published_date": result.get("published_date"),
                            "extra_snippets": result.get("extra_snippets", [])
                        })

                return {
                    "results": results,
                    "query": query,
                    "success": True,
                    "total_results": len(results)
                }

        except httpx.HTTPError as e:
            return {
                "results": [],
                "query": query,
                "success": False,
                "error": str(e)
            }

    def search_news(self, query: str, count: int = 10) -> Dict:
        """Search for recent news articles.

        Args:
            query: The search query
            count: Number of results

        Returns:
            Search results filtered for recent content
        """
        return self.search(query, count=count, freshness="pw")

    def format_results_for_llm(self, search_results: Dict) -> str:
        """Format search results into a readable string for LLM consumption.

        Args:
            search_results: Results from search() method

        Returns:
            Formatted string with search results
        """
        if not search_results["success"]:
            return f"Search failed: {search_results.get('error', 'Unknown error')}"

        if not search_results["results"]:
            return f"No results found for query: {search_results['query']}"

        output = f"Search results for '{search_results['query']}':\n\n"

        for i, result in enumerate(search_results["results"], 1):
            output += f"{i}. {result['title']}\n"
            output += f"   URL: {result['url']}\n"
            output += f"   {result['description']}\n"

            if result.get("published_date"):
                output += f"   Published: {result['published_date']}\n"

            if result.get("extra_snippets"):
                output += f"   Additional info: {' '.join(result['extra_snippets'][:2])}\n"

            output += "\n"

        return output


# Tool function for LLM tool use
def brave_search(query: str, count: int = 10, freshness: Optional[str] = None) -> str:
    """Search the web using Brave Search API.

    This function is designed to be used as a tool by LLMs.

    Args:
        query: The search query string
        count: Number of results to return (default: 10)
        freshness: Time filter - 'pd' (day), 'pw' (week), 'pm' (month), 'py' (year)

    Returns:
        Formatted string with search results
    """
    tool = BraveSearchTool()
    results = tool.search(query, count, freshness)
    return tool.format_results_for_llm(results)
