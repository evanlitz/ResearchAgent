"""Cost tracking utilities for tracking API usage and costs."""

from typing import Dict


# Pricing per million tokens (as of Dec 2025)
PRICING = {
    # Claude models
    "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    "claude-sonnet-4-20250514": {"input": 3.00, "output": 15.00},

    # OpenAI models
    "gpt-4o": {"input": 2.50, "output": 10.00},
}


class CostTracker:
    """Tracks token usage and calculates costs across API calls."""

    def __init__(self):
        """Initialize cost tracker."""
        self.usage = {}  # model -> {input_tokens, output_tokens}
        self.total_cost = 0.0

    def add_usage(self, model: str, input_tokens: int, output_tokens: int):
        """Add token usage for a model.

        Args:
            model: Model identifier
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens used
        """
        if model not in self.usage:
            self.usage[model] = {"input": 0, "output": 0}

        self.usage[model]["input"] += input_tokens
        self.usage[model]["output"] += output_tokens

        # Calculate cost
        if model in PRICING:
            input_cost = (input_tokens / 1_000_000) * PRICING[model]["input"]
            output_cost = (output_tokens / 1_000_000) * PRICING[model]["output"]
            self.total_cost += input_cost + output_cost

    def get_summary(self) -> Dict:
        """Get cost summary.

        Returns:
            Dictionary with usage breakdown and total cost
        """
        breakdown = {}
        for model, tokens in self.usage.items():
            if model in PRICING:
                input_cost = (tokens["input"] / 1_000_000) * PRICING[model]["input"]
                output_cost = (tokens["output"] / 1_000_000) * PRICING[model]["output"]
                breakdown[model] = {
                    "input_tokens": tokens["input"],
                    "output_tokens": tokens["output"],
                    "total_tokens": tokens["input"] + tokens["output"],
                    "cost": input_cost + output_cost
                }

        return {
            "breakdown": breakdown,
            "total_cost": self.total_cost,
            "total_tokens": sum(t["input"] + t["output"] for t in self.usage.values())
        }

    def print_summary(self):
        """Print formatted cost summary."""
        summary = self.get_summary()

        print("\n" + "-"*80)
        print("COST SUMMARY")
        print("-"*80)

        for model, data in summary["breakdown"].items():
            model_name = model.split("-")[0].title() + " " + model.split("-")[1].title()
            print(f"\n{model_name}:")
            print(f"  Input tokens:  {data['input_tokens']:,}")
            print(f"  Output tokens: {data['output_tokens']:,}")
            print(f"  Cost: ${data['cost']:.4f}")

        print(f"\nTotal tokens: {summary['total_tokens']:,}")
        print(f"Total cost: ${summary['total_cost']:.4f}")
        print("-"*80 + "\n")
