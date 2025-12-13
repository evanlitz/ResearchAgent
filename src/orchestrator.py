"""Orchestrator - Coordinates the multi-agent research workflow."""

from typing import Dict, Optional
from src.agents.prompt_engineer import PromptEngineerAgent
from src.agents.planner import PlannerAgent
from src.agents.researcher import ResearcherAgent
from src.agents.reviewer import ReviewerAgent
from src.utils.output import OutputManager
from src.utils.validation import check_api_keys_or_exit
from src.utils.cost_tracker import CostTracker


class ResearchOrchestrator:
    """Coordinates the multi-agent research workflow."""

    def __init__(
        self,
        prompt_engineer_model: Optional[str] = None,
        planner_model: Optional[str] = None,
        researcher_model: Optional[str] = None,
        reviewer_model: Optional[str] = None,
        output_dir: str = "research_reports"
    ):
        """Initialize the orchestrator.

        Args:
            prompt_engineer_model: Model for Prompt Engineer agent
            planner_model: Model for Planner agent
            researcher_model: Model for Researcher agent
            reviewer_model: Model for Reviewer agent
            output_dir: Directory for output files
        """
        # Validate API keys before initializing agents
        check_api_keys_or_exit()

        self.prompt_engineer = PromptEngineerAgent(model=prompt_engineer_model) if prompt_engineer_model else PromptEngineerAgent()
        self.planner = PlannerAgent(model=planner_model) if planner_model else PlannerAgent()
        self.researcher = ResearcherAgent(model=researcher_model) if researcher_model else ResearcherAgent()
        self.reviewer = ReviewerAgent(model=reviewer_model) if reviewer_model else ReviewerAgent()
        self.output_manager = OutputManager(output_dir=output_dir)
        self.cost_tracker = CostTracker()

    def _prompt_engineering_loop(self, topic: str) -> str:
        """Interactive loop with Prompt Engineer agent to enhance research query.

        Args:
            topic: Original user research topic

        Returns:
            Final research query (enhanced or original, based on user choice)
        """
        print("\n" + "="*80)
        print("PROMPT ENGINEERING PHASE")
        print("="*80 + "\n")

        conversation_history = []
        final_query = topic

        while True:
            # Get enhancement from Prompt Engineer
            print("Analyzing and enhancing your research query...\n")
            enhancement = self.prompt_engineer.enhance_query(topic, conversation_history, self.cost_tracker)

            # Display enhanced query
            print("\n" + "-"*80)
            print("ENHANCED RESEARCH QUERY")
            print("-"*80)
            print(f"\n{enhancement.get('enhanced_query', topic)}\n")

            # Display query type and focus areas
            print(f"Query Type: {enhancement.get('query_type', 'general')}")
            print(f"Recommended Search Depth: {enhancement.get('recommended_search_depth', 'basic')}")

            if enhancement.get('suggested_focus_areas'):
                print(f"\nSuggested Focus Areas:")
                for area in enhancement['suggested_focus_areas']:
                    print(f"  - {area}")

            # Display source guidance
            source_guidance = enhancement.get('source_guidance', {})
            if source_guidance.get('prefer') or source_guidance.get('avoid'):
                print(f"\nSource Guidance:")
                if source_guidance.get('prefer'):
                    print(f"  Prefer: {', '.join(source_guidance['prefer'])}")
                if source_guidance.get('avoid'):
                    print(f"  Avoid: {', '.join(source_guidance['avoid'])}")

            # Display clarifying questions
            questions = enhancement.get('clarifying_questions', [])
            if questions:
                print(f"\nClarifying Questions:")
                for i, q in enumerate(questions, 1):
                    print(f"  {i}. {q}")

            # Display reasoning
            if enhancement.get('reasoning'):
                print(f"\nReasoning: {enhancement['reasoning']}")

            # Get user input
            print("\n" + "-"*80)
            print("OPTIONS:")
            print("  [1] Accept enhanced query and continue to research")
            print("  [2] Answer clarifying questions to refine further")
            print("  [3] Add additional information/requirements to enhanced query")
            print("  [4] Use my original query instead")
            print("  [5] Re-prompt (start enhancement over)")
            print("-"*80)

            choice = input("\nYour choice (1-5): ").strip()

            if choice == "1":
                # Accept and continue
                final_query = enhancement.get('enhanced_query', topic)
                print(f"\nProceeding with enhanced query: {final_query[:100]}...\n")
                break

            elif choice == "2":
                # Answer clarifying questions
                if not questions:
                    print("\nNo clarifying questions available. Proceeding with enhancement.\n")
                    final_query = enhancement.get('enhanced_query', topic)
                    break

                print("\nPlease answer the clarifying questions:")
                answers = []
                for i, q in enumerate(questions, 1):
                    answer = input(f"\n{i}. {q}\nYour answer: ").strip()
                    answers.append(f"Q: {q}\nA: {answer}")

                # Add to conversation history
                conversation_history.append({
                    "role": "assistant",
                    "content": f"I have these clarifying questions: {', '.join(questions)}"
                })
                conversation_history.append({
                    "role": "user",
                    "content": f"Here are my answers:\n" + "\n\n".join(answers)
                })

                # Update topic with answers for next iteration
                topic = f"{topic}\n\nAdditional context:\n" + "\n".join(answers)
                print("\nRefining query based on your answers...\n")
                # Loop continues

            elif choice == "3":
                # Add additional information
                print("\nWhat would you like to add to the enhanced query?")
                print("(e.g., 'also include future predictions', 'add section on environmental impact', etc.)")
                addition = input("\nAdd: ").strip()

                if addition:
                    # Add to conversation history
                    current_enhanced = enhancement.get('enhanced_query', topic)
                    conversation_history.append({
                        "role": "assistant",
                        "content": f"Here is the enhanced query: {current_enhanced}"
                    })
                    conversation_history.append({
                        "role": "user",
                        "content": f"Please add this to the research query: {addition}"
                    })

                    # Update topic to include the addition
                    topic = f"{current_enhanced}\n\nAdditional requirement: {addition}"
                    print(f"\nAdding '{addition}' to the query...\n")
                else:
                    print("\nNo addition provided. Showing current enhancement again.\n")
                # Loop continues

            elif choice == "4":
                # Use original
                print(f"\nProceeding with original query: {topic}\n")
                final_query = topic
                break

            elif choice == "5":
                # Re-prompt
                new_topic = input("\nEnter new research query: ").strip()
                if new_topic:
                    topic = new_topic
                    conversation_history = []  # Reset history
                    print("\nStarting fresh with new query...\n")
                else:
                    print("\nNo new query provided. Using current query.\n")
                # Loop continues

            else:
                print("\nInvalid choice. Please enter 1, 2, 3, 4, or 5.")
                # Loop continues

        return final_query

    def run_research(self, topic: str, max_iterations: int = 1) -> Dict:
        """Run the complete research workflow.

        Workflow:
            0. Prompt Engineer enhances query (interactive)
            1. Planner creates research plan
            2. Researcher conducts research
            3. Reviewer evaluates research
            4. (Optional) Researcher revises based on feedback
            5. Save outputs

        Args:
            topic: Research topic
            max_iterations: Maximum revision iterations (default: 1)

        Returns:
            Dictionary with:
                - topic: Research topic
                - enhanced_topic: Enhanced research query (if different)
                - plan: Research plan
                - research: Final research result
                - review: Review feedback
                - markdown_path: Path to markdown output
                - json_path: Path to JSON output
                - iterations: Number of iterations performed
        """
        # Step 0: Prompt Engineering (Interactive)
        enhanced_topic = self._prompt_engineering_loop(topic)

        print("\n" + "="*80)
        print(f"RESEARCH WORKFLOW STARTED: {enhanced_topic[:60]}...")
        print("="*80 + "\n")

        # Step 1: Planning
        print("[1/5] PLANNING")
        plan = self.planner.create_plan(enhanced_topic, self.cost_tracker)
        print(f"  - Created outline with {len(plan.get('outline', []))} topics")
        print(f"  - Generated {len(plan.get('search_queries', []))} search queries")
        print()

        # Step 2: Initial Research
        print("[2/5] RESEARCH")
        research_result = self.researcher.conduct_research(enhanced_topic, plan, cost_tracker=self.cost_tracker)
        print(f"  - Found {len(research_result.get('sources_used', []))} sources")
        print()

        # Step 3: Review
        print("[3/5] REVIEW")
        review = self.reviewer.review_research(enhanced_topic, plan, research_result, self.cost_tracker)
        print(f"  - Quality score: {review.get('quality_score', 0)}/10")
        print()

        iterations = 0

        # Step 4: Revision (if needed and within iteration limit)
        if review.get("needs_revision", False) and iterations < max_iterations:
            iterations += 1
            print(f"[4/5] REVISION (Iteration {iterations})")
            print("  - Conducting revision based on feedback...")

            research_result = self.researcher.conduct_research(
                enhanced_topic,
                plan,
                is_revision=True,
                original_research=research_result,
                reviewer_feedback=review,
                cost_tracker=self.cost_tracker
            )

            # Re-review after revision
            review = self.reviewer.review_research(enhanced_topic, plan, research_result, self.cost_tracker)
            print(f"  - Revised score: {review.get('quality_score', 0)}/10")
            print()

        # Step 5: Save outputs
        print(f"[{4 if iterations == 0 else 5}/5] SAVING")

        output_paths = self.output_manager.save_research_report(
            topic=enhanced_topic,
            report_content=research_result.get("report", ""),
            search_queries=research_result.get("queries_executed", []),
            sources=research_result.get("sources_used", []),
            quality_score=review.get("quality_score"),
            reviewer_feedback=review.get("specific_feedback"),
            metadata={
                "iterations": iterations,
                "original_query": topic if topic != enhanced_topic else None,
                "planner_model": self.planner.model,
                "researcher_model": self.researcher.model,
                "reviewer_model": self.reviewer.model,
                "prompt_engineer_model": self.prompt_engineer.model
            }
        )

        print(f"  - Markdown: {output_paths['markdown_path']}")
        print(f"  - JSON: {output_paths['json_path']}")
        print()

        print("="*80)
        print("RESEARCH COMPLETE")
        print("="*80 + "\n")

        # Display cost summary
        self.cost_tracker.print_summary()

        return {
            "topic": topic,
            "enhanced_topic": enhanced_topic,
            "plan": plan,
            "research": research_result,
            "review": review,
            "markdown_path": output_paths["markdown_path"],
            "json_path": output_paths["json_path"],
            "iterations": iterations,
            "quality_score": review.get("quality_score", 0)
        }
