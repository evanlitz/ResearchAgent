"""Web scraping tool for extracting content from URLs."""

from typing import Dict, Optional
import httpx
from bs4 import BeautifulSoup
from src.utils.retry import retry_with_backoff


class WebScraperTool:
    """Tool for scraping and extracting content from web pages."""

    def __init__(self, timeout: int = 30):
        """Initialize web scraper.

        Args:
            timeout: Request timeout in seconds (default: 30)
        """
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    @retry_with_backoff(max_retries=2, initial_delay=1.0, exceptions=(httpx.HTTPError, Exception))
    def scrape_url(self, url: str, max_length: int = 10000) -> Dict:
        """Scrape content from a URL.

        Args:
            url: The URL to scrape
            max_length: Maximum length of extracted text (to avoid token limits)

        Returns:
            Dictionary with keys:
                - url: Original URL
                - title: Page title
                - text: Extracted text content
                - success: Boolean indicating success
                - error: Error message if failed
        """
        try:
            with httpx.Client() as client:
                response = client.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    follow_redirects=True
                )
                response.raise_for_status()

                # Parse HTML
                soup = BeautifulSoup(response.text, 'lxml')

                # Remove script and style elements
                for script in soup(["script", "style", "nav", "footer", "header"]):
                    script.decompose()

                # Get title
                title = soup.title.string if soup.title else "No title"

                # Extract text from main content
                # Try to find main content area first
                main_content = (
                    soup.find("main") or
                    soup.find("article") or
                    soup.find("div", class_="content") or
                    soup.body
                )

                if main_content:
                    text = main_content.get_text(separator='\n', strip=True)
                else:
                    text = soup.get_text(separator='\n', strip=True)

                # Clean up extra whitespace
                lines = [line.strip() for line in text.splitlines() if line.strip()]
                text = '\n'.join(lines)

                # Truncate if too long
                if len(text) > max_length:
                    text = text[:max_length] + "\n... [Content truncated]"

                return {
                    "url": url,
                    "title": title,
                    "text": text,
                    "success": True,
                    "length": len(text)
                }

        except httpx.HTTPError as e:
            return {
                "url": url,
                "title": "",
                "text": "",
                "success": False,
                "error": f"HTTP error: {str(e)}"
            }
        except Exception as e:
            return {
                "url": url,
                "title": "",
                "text": "",
                "success": False,
                "error": f"Scraping error: {str(e)}"
            }

    def format_scraped_content(self, scraped_data: Dict) -> str:
        """Format scraped content for LLM consumption.

        Args:
            scraped_data: Result from scrape_url()

        Returns:
            Formatted string with scraped content
        """
        if not scraped_data["success"]:
            return f"Failed to scrape {scraped_data['url']}: {scraped_data.get('error', 'Unknown error')}"

        output = f"Content from: {scraped_data['url']}\n"
        output += f"Title: {scraped_data['title']}\n"
        output += f"Length: {scraped_data['length']} characters\n\n"
        output += "--- Content ---\n"
        output += scraped_data['text']

        return output


# Tool function for LLM tool use
def scrape_webpage(url: str, max_length: int = 10000) -> str:
    """Scrape and extract text content from a web page.

    This function is designed to be used as a tool by LLMs.

    Args:
        url: The URL to scrape
        max_length: Maximum length of text to extract (default: 10000 characters)

    Returns:
        Formatted string with scraped content
    """
    scraper = WebScraperTool()
    result = scraper.scrape_url(url, max_length)
    return scraper.format_scraped_content(result)
