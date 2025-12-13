"""Main entry point for the Research Agent system."""

import sys
from typing import Dict, Optional
from src.orchestrator import ResearchOrchestrator


class ResearchAgent:
    """Main interface for the multi-agent research system."""

    def __init__(
        self,
        prompt_engineer_model: Optional[str] = None,
        planner_model: Optional[str] = None,
        researcher_model: Optional[str] = None,
        reviewer_model: Optional[str] = None,
        output_dir: str = "research_reports"
    ):
        """Initialize the Research Agent.

        Args:
            prompt_engineer_model: Model for Prompt Engineer agent (default: gpt-4o)
            planner_model: Model for Planner agent (default: claude-3-haiku)
            researcher_model: Model for Researcher agent (default: claude-sonnet-4)
            reviewer_model: Model for Reviewer agent (default: gpt-4o)
            output_dir: Directory for output files
        """
        self.orchestrator = ResearchOrchestrator(
            prompt_engineer_model=prompt_engineer_model,
            planner_model=planner_model,
            researcher_model=researcher_model,
            reviewer_model=reviewer_model,
            output_dir=output_dir
        )

    def research(self, topic: str, max_iterations: int = 1) -> Dict:
        """Conduct research on a topic.

        Args:
            topic: Research topic or question
            max_iterations: Maximum revision iterations (default: 1)

        Returns:
            Dictionary containing research results and metadata
        """
        return self.orchestrator.run_research(topic, max_iterations)


def main():
    """Command-line interface for the research agent."""
    if len(sys.argv) < 2:
        print("Usage: python -m src.main <research_topic>")
        print("\nExample:")
        print('  python -m src.main "What are the latest breakthroughs in fusion energy?"')
        sys.exit(1)

    topic = " ".join(sys.argv[1:])

    print(f"\nStarting research on: {topic}\n")

    agent = ResearchAgent()
    result = agent.research(topic)

    print("\n" + "="*80)
    print("RESEARCH SUMMARY")
    print("="*80)
    print(f"Original Topic: {result['topic']}")
    if result.get('enhanced_topic') and result['enhanced_topic'] != result['topic']:
        print(f"Enhanced Topic: {result['enhanced_topic'][:100]}...")
    print(f"Quality Score: {result['quality_score']}/10")
    print(f"Iterations: {result['iterations']}")
    print(f"\nMarkdown Report: {result['markdown_path']}")
    print(f"JSON Data: {result['json_path']}")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
