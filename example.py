"""Example usage of the Research Agent."""

from src.main import ResearchAgent


def main():
    """Run example research queries."""

    # Initialize the research agent
    agent = ResearchAgent()

    # Example 1: General research topic
    print("Example 1: General Research")
    print("-" * 80)
    result1 = agent.research("The future of computing")
    print(f"Research complete! Score: {result1['quality_score']}/10")
    print(f"Report saved to: {result1['markdown_path']}\n")

    # Example 2: Current events
    # Uncomment to run:
    # print("Example 2: Current Events")
    # print("-" * 80)
    # result2 = agent.research("Latest developments in AI in December 2025")
    # print(f"Research complete! Score: {result2['quality_score']}/10")
    # print(f"Report saved to: {result2['markdown_path']}\n")

    # Example 3: Sports scores (current events)
    # Uncomment to run:
    # print("Example 3: Sports Information")
    # print("-" * 80)
    # result3 = agent.research("NBA standings and recent game results")
    # print(f"Research complete! Score: {result3['quality_score']}/10")
    # print(f"Report saved to: {result3['markdown_path']}\n")


if __name__ == "__main__":
    main()
