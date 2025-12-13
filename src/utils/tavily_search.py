"""Tavily Search API integration tool - optimized for AI research."""

import os
from typing import Dict, List, Optional
import httpx
from dotenv import load_dotenv
from src.utils.retry import retry_with_backoff

load_dotenv()


class TavilySearchTool:
    """Tool for performing AI-optimized web searches using Tavily API."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize Tavily Search tool.

        Args:
            api_key: Tavily API key. If None, reads from TAVILY_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY not found in environment variables")

        self.base_url = "https://api.tavily.com/search"

    @retry_with_backoff(max_retries=3, initial_delay=1.0, exceptions=(httpx.HTTPError,))
    def search(
        self,
        query: str,
        search_depth: str = "basic",
        max_results: int = 5,
        include_answer: bool = True,
        include_raw_content: bool = False
    ) -> Dict:
        """Perform a web search using Tavily API.

        Args:
            query: The search query string
            search_depth: "basic" (faster) or "advanced" (more thorough)
            max_results: Number of results to return (default: 5)
            include_answer: Whether to include AI-generated answer summary
            include_raw_content: Whether to include full page content (increases tokens)

        Returns:
            Dictionary containing search results with keys:
                - answer: AI-generated answer (if include_answer=True)
                - results: List of search result dictionaries
                - query: Original query
                - success: Boolean indicating if search succeeded
        """
        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": search_depth,
            "max_results": max_results,
            "include_answer": include_answer,
            "include_raw_content": include_raw_content,
            "include_images": False,
            "include_domains": [],
            "exclude_domains": []
        }

        try:
            with httpx.Client() as client:
                response = client.post(
                    self.base_url,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                # Extract relevant information from results
                results = []
                for result in data.get("results", []):
                    results.append({
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "content": result.get("content", ""),
                        "score": result.get("score", 0.0),
                        "published_date": result.get("published_date")
                    })

                return {
                    "answer": data.get("answer", "No answer provided"),
                    "results": results,
                    "query": query,
                    "success": True,
                    "total_results": len(results)
                }

        except httpx.HTTPError as e:
            return {
                "answer": "",
                "results": [],
                "query": query,
                "success": False,
                "error": str(e)
            }

    def search_advanced(self, query: str, max_results: int = 5) -> Dict:
        """Perform an advanced (deeper) search.

        Args:
            query: The search query
            max_results: Number of results

        Returns:
            Search results with deeper analysis
        """
        return self.search(query, search_depth="advanced", max_results=max_results)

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

        output = f"Tavily Search results for '{search_results['query']}':\n\n"

        # Include AI-generated answer if available
        if search_results.get("answer"):
            output += f"AI Summary: {search_results['answer']}\n\n"
            output += "Detailed Results:\n\n"

        for i, result in enumerate(search_results["results"], 1):
            output += f"{i}. {result['title']}\n"
            output += f"   URL: {result['url']}\n"
            output += f"   Relevance Score: {result['score']:.2f}\n"
            output += f"   {result['content']}\n"

            if result.get("published_date"):
                output += f"   Published: {result['published_date']}\n"

            output += "\n"

        return output


# Tool function for LLM tool use
def tavily_search(
    query: str,
    search_depth: str = "basic",
    max_results: int = 5
) -> str:
    """Search the web using Tavily API (AI-optimized for research).

    This function is designed to be used as a tool by LLMs.
    Tavily provides better results for research queries compared to general search.

    Args:
        query: The search query string
        search_depth: "basic" (faster) or "advanced" (deeper analysis)
        max_results: Number of results to return (default: 5)

    Returns:
        Formatted string with search results including AI-generated answer
    """
    tool = TavilySearchTool()
    results = tool.search(query, search_depth, max_results)
    return tool.format_results_for_llm(results)
