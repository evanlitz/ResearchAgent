# Research Agent Usage Guide

## Overview

The Research Agent is a multi-agent AI system that conducts comprehensive web research on any topic. It includes an interactive Prompt Engineering phase that helps you refine your research query for better results.

## Complete Workflow

### Phase 0: Prompt Engineering (Interactive)

When you start a research request, the Prompt Engineer agent will:

1. **Analyze your query** and enhance it with comprehensive details
2. **Identify the query type** (technical, current events, controversial, historical, how-to, comparison)
3. **Suggest focus areas** and search depth
4. **Ask clarifying questions** to improve the research
5. **Provide source guidance** (what sources to prefer/avoid)

You will then see these options:

```
OPTIONS:
  [1] Accept enhanced query and continue to research
  [2] Answer clarifying questions to refine further
  [3] Add additional information/requirements to enhanced query
  [4] Use my original query instead
  [5] Re-prompt (start enhancement over)
```

**Option 1**: Accept the enhanced query and proceed to research
**Option 2**: Answer the clarifying questions to get a more refined enhancement
**Option 3**: Add specific information to the enhanced query (incremental addition)
**Option 4**: Skip enhancement and use your original query
**Option 5**: Start over with a completely new query

### Phase 1-5: Research Workflow

Once you accept a query (enhanced or original), the system proceeds with:

1. **Planning** - Creates research plan with outline and search queries
2. **Research** - Conducts autonomous web research (3-7 searches)
3. **Review** - Evaluates research quality (0-10 score)
4. **Revision** - (Optional) Improves research based on feedback
5. **Output** - Saves Markdown report and JSON data

## Running Research

### Method 1: Using example.py

```python
from src.main import ResearchAgent

# Initialize agent
agent = ResearchAgent()

# Start research (interactive prompt engineering will begin)
result = agent.research("quantum computing")

# Access results
print(f"Quality Score: {result['quality_score']}/10")
print(f"Report saved to: {result['markdown_path']}")
```

### Method 2: Using main.py CLI

```bash
python -m src.main "your research topic here"
```

This will start the interactive prompt engineering phase in your terminal.

### Method 3: Using orchestrator directly

```python
from src.orchestrator import ResearchOrchestrator

orchestrator = ResearchOrchestrator(
    prompt_engineer_model="gpt-4o",  # Default
    planner_model="claude-3-haiku-20240307",  # Default
    researcher_model="claude-3-haiku-20240307",  # Default
    reviewer_model="gpt-4o"  # Default
)

result = orchestrator.run_research("your topic")
```

## Example Interactions

### Example 1: Simple Query Enhancement

**Your Query**: "quantum computing"

**Enhanced Query**:
> Provide a comprehensive overview of quantum computing, including: fundamental principles (superposition, entanglement, quantum gates), current technological state (qubit counts, error rates, major hardware approaches), key industry players and their progress (IBM, Google, IonQ, etc.), practical applications (cryptography, drug discovery, optimization), timeline for quantum advantage, and both optimistic and skeptical expert perspectives on near-term viability.

**Clarifying Questions**:
1. Is this for academic study, professional use, or general understanding?
2. Do you want deep technical details or a high-level overview?

You can then:
- Accept this enhancement (Option 1)
- Answer the questions for further refinement (Option 2)
- Add specific information like "also include future predictions for 2030" (Option 3)
- Use your original simple query (Option 4)
- Try a different query (Option 5)

### Example 2: Adding Information to Enhanced Query

**Your Query**: "latest developments in AI regulation 2024"

**Enhanced Query**:
> Provide a comprehensive overview of AI regulation developments in 2024, including: major legislative initiatives (EU AI Act, US executive orders, state-level bills), key regulatory frameworks being proposed or enacted, industry self-regulation efforts, international coordination attempts, areas of regulatory consensus vs. disagreement, and near-term implementation timelines. Focus on credible policy sources and recent news.

**You choose Option 3** and add:
```
Add: also include what the near future (2025-2027) might look like for AI regulation
```

**New Enhanced Query** (shown in next iteration):
> Provide a comprehensive overview of AI regulation developments in 2024, including: major legislative initiatives (EU AI Act, US executive orders, state-level bills), key regulatory frameworks being proposed or enacted, industry self-regulation efforts, international coordination attempts, areas of regulatory consensus vs. disagreement, and near-term implementation timelines. Additionally, analyze predicted regulatory trends for 2025-2027, including anticipated new legislation, areas of likely regulatory expansion, and expert forecasts on global AI governance evolution. Focus on credible policy sources and recent news.

You can now accept this updated query, add more information, or choose other options.

### Example 3: Controversial Topic

**Your Query**: "climate change"

**Query Type**: controversial

**Enhanced Query**:
> Provide a balanced, fact-based overview of climate change, including: scientific consensus on causes and evidence, projected impacts on different regions, current mitigation and adaptation strategies, economic implications, diverse perspectives from climate scientists and policy experts, areas of scientific agreement and uncertainty, and ongoing debates. Prioritize peer-reviewed research and credible expert sources. Present facts clearly separated from opinion.

**Source Guidance**:
- Prefer: peer-reviewed research, climate scientists, IPCC reports
- Avoid: politically biased sources, non-expert opinions presented as fact

**Clarifying Questions**:
1. Do you want equal weight to scientific consensus and alternative viewpoints?
2. Should the research focus on global impacts, specific regions, or policy solutions?
3. Is this for understanding the science, policy implications, or both?

### Example 4: Skipping Enhancement

If you prefer your original query, simply choose Option 4:

```
Your choice (1-5): 4

Proceeding with original query: quantum computing

================================================================================
RESEARCH WORKFLOW STARTED: quantum computing
================================================================================
```

## Model Configuration

You can customize which models are used for each agent:

```python
agent = ResearchAgent(
    prompt_engineer_model="gpt-4o",  # For query enhancement
    planner_model="claude-3-haiku-20240307",  # For planning
    researcher_model="claude-3-haiku-20240307",  # For research
    reviewer_model="gpt-4o"  # For evaluation
)
```

**Note**: The Prompt Engineer uses GPT-4o by default for its strong instruction-following and JSON formatting capabilities.

## Output Files

After research completes, you'll find:

1. **Markdown Report** (`research_reports/topic_TIMESTAMP.md`)
   - Human-readable report
   - Includes sources and metadata
   - Quality score and feedback

2. **JSON Data** (`research_reports/topic_TIMESTAMP.json`)
   - Structured data
   - Search queries executed
   - Full metadata including models used

## Tips for Best Results

1. **Let the Prompt Engineer help**: Even simple queries benefit from enhancement
2. **Answer clarifying questions**: They help tailor the research to your needs
3. **Add incrementally**: Use Option 3 to add specific requirements without losing the base enhancement (e.g., "also include future predictions")
4. **Iterate if needed**: Use Option 5 to try different phrasings
5. **Check query type**: The system adapts its approach based on topic type
6. **Review source guidance**: Helps ensure credible, relevant sources

## Environment Setup

Make sure your `.env` file contains all required API keys. The system will validate these on startup and exit with a clear error message if any are missing.

```env
# Required
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here

# At least one search engine API key (Brave or Tavily required)
BRAVE_API_KEY=your-brave-key-here
TAVILY_API_KEY=your-tavily-key-here
```

### API Key Validation

The system validates API keys on startup. If any required keys are missing, you'll see:

```
================================================================================
ERROR: Missing Required API Keys
================================================================================

  - ANTHROPIC_API_KEY not found in environment
  - At least one search engine API key required (BRAVE_API_KEY or TAVILY_API_KEY)

Please add the missing API keys to your .env file.
See .env.example for the required format.

================================================================================
```

## Cost Tracking

At the end of each research session, you'll see a detailed cost breakdown:

```
--------------------------------------------------------------------------------
COST SUMMARY
--------------------------------------------------------------------------------

Gpt 4o:
  Input tokens:  4,823
  Output tokens: 1,245
  Cost: $0.0245

Claude Sonnet:
  Input tokens:  11,234
  Output tokens: 2,891
  Cost: $0.0771

Total tokens: 20,193
Total cost: $0.1016
--------------------------------------------------------------------------------
```

This helps you track API costs per research task. Typical costs range from $0.10-$0.25 per report.

## Reliability Features

### Automatic Retry

The system automatically retries failed requests with exponential backoff:

- **API calls** (Anthropic, OpenAI): 3 retries
- **Web searches** (Brave, Tavily): 3 retries
- **Web scraping**: 2 retries

If a request fails temporarily (network issue, rate limit), you'll see:

```
  - Retry 1/3 after 1.0s...
  - Retry 2/3 after 2.0s...
```

This improves reliability for transient failures without manual intervention.

## Troubleshooting

**Q: The prompt engineering phase isn't starting**
A: Make sure you have OPENAI_API_KEY in your .env file (required for Prompt Engineer)

**Q: Can I skip the prompt engineering phase?**
A: Yes, choose Option 4 to use your original query

**Q: How do I add specific information to the enhanced query?**
A: Choose Option 3 and type what you'd like to add (e.g., "also include future trends")

**Q: How do I provide a completely different query?**
A: Choose Option 5 during the prompt engineering phase

**Q: The enhancement is too verbose**
A: Choose Option 4 to use your original simpler query, or choose Option 5 and rephrase

**Q: Can I run this non-interactively?**
A: Currently the prompt engineering phase requires interaction. You can choose Option 1 or 4 immediately to proceed quickly.
