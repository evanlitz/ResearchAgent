# Research Agent

A multi-agent AI system that conducts comprehensive web research on any topic, producing detailed reports with citations, statistics, and balanced perspectives.

## Overview

ResearchAgent uses a sophisticated multi-agent workflow to transform simple research queries into high-quality reports. The system features an interactive prompt engineering phase that refines your query before conducting autonomous web searches and synthesizing findings into structured reports.

## Key Features

- **Interactive Prompt Engineering**: Enhances vague queries into comprehensive research prompts with clarifying questions and source guidance
- **Multi-Agent Architecture**: Four specialized agents (Prompt Engineer, Planner, Researcher, Reviewer) working in sequence
- **Autonomous Research**: Conducts 3-7 web searches autonomously, adapting strategy based on findings
- **Quality Enforcement**: Requires concrete examples, opposing viewpoints, direct quotes, and specific data points
- **Automated Review & Revision**: Scores reports 0-10 and can trigger automatic improvements
- **Dual Output Format**: Generates both Markdown reports (human-readable) and JSON data (structured)

## Architecture

```
User Query → Prompt Engineer (interactive) → Planner → Researcher → Reviewer → Report
```

**Agents:**
- **Prompt Engineer Agent** (GPT-4o): Enhances queries, identifies topic type, asks clarifying questions, provides source guidance
- **Planner Agent** (Claude 3 Haiku): Creates research outlines and generates strategic search queries
- **Researcher Agent** (Claude Sonnet 4): Executes searches autonomously, extracts information, synthesizes comprehensive reports
- **Reviewer Agent** (GPT-4o): Evaluates report quality, provides feedback, triggers revisions if needed

## Prerequisites

You will need API keys from the following services:

**Required:**
- **Anthropic API** - For Claude models (Planner and Researcher agents)
  - Sign up at: https://console.anthropic.com/
- **OpenAI API** - For GPT-4o (Prompt Engineer and Reviewer agents)
  - Sign up at: https://platform.openai.com/

**At least one search engine API (required):**
- **Brave Search API** - Privacy-focused web search
  - Sign up at: https://brave.com/search/api/
- **Tavily API** - AI-optimized research search
  - Sign up at: https://tavily.com/

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/research-agent.git
cd research-agent
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Required Python version: 3.10+

### 3. Set Up API Keys

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit the `.env` file and add your API keys:

```env
# Required - Anthropic API for Claude models
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Required - OpenAI API for GPT-4o
OPENAI_API_KEY=sk-your-key-here

# Required - At least one search engine
BRAVE_API_KEY=your-brave-key-here
TAVILY_API_KEY=your-tavily-key-here

# Optional - Additional search engines
EXA_API_KEY=your-exa-key-here
```

**Important:** Without valid API keys, the system will not function. You must have both Anthropic and OpenAI keys, plus at least one search engine API key.

## Quick Start

### Basic Usage

```python
from src.main import ResearchAgent

# Initialize the agent
agent = ResearchAgent()

# Conduct research (interactive prompt engineering will start)
result = agent.research("quantum computing")

# View results
print(f"Quality Score: {result['quality_score']}/10")
print(f"Markdown Report: {result['markdown_path']}")
print(f"JSON Data: {result['json_path']}")
```

### Command Line Usage

```bash
python -m src.main "your research topic here"
```

### Using example.py

Run the included example script:

```bash
python example.py
```

This will start an interactive research session where you can test different queries.

## Interactive Workflow

When you start a research request, the system will:

1. **Prompt Engineering Phase** (Interactive):
   - Display an enhanced version of your query
   - Show query type, focus areas, and source guidance
   - Ask clarifying questions
   - Give you 5 options:
     - [1] Accept enhanced query and continue
     - [2] Answer clarifying questions to refine
     - [3] Add additional requirements
     - [4] Use original query instead
     - [5] Start over with new query

2. **Research Phase** (Autonomous):
   - Planner creates research outline
   - Researcher conducts 3-7 web searches
   - Researcher synthesizes findings into report

3. **Review Phase** (Autonomous):
   - Reviewer scores report 0-10
   - If score < 7, triggers automatic revision
   - Final report saved to research_reports/

## Configuration

### Custom Model Selection

```python
agent = ResearchAgent(
    prompt_engineer_model="gpt-4o",              # Default
    planner_model="claude-3-haiku-20240307",     # Default
    researcher_model="claude-sonnet-4-20250514", # Default
    reviewer_model="gpt-4o"                      # Default
)
```

### Custom Output Directory

```python
agent = ResearchAgent(output_dir="my_reports")
```

## Output Files

After research completes, you'll find two files in the `research_reports/` directory:

1. **Markdown Report** (`YYYYMMDD_HHMMSS_topic.md`)
   - Human-readable formatted report
   - Executive summary and detailed sections
   - Source citations and metadata
   - Quality score and reviewer feedback

2. **JSON Data** (`YYYYMMDD_HHMMSS_topic.json`)
   - Structured data format
   - All sources with descriptions
   - Search queries executed
   - Full metadata including models used

## Cost Estimation

Typical cost per research report: **$0.10 - $0.25**

Breakdown:
- Prompt Engineer (GPT-4o): ~$0.02
- Planner (Claude Haiku): ~$0.001
- Researcher (Claude Sonnet 4): ~$0.06-$0.12
- Reviewer (GPT-4o): ~$0.02
- Revision (if triggered): +$0.06-$0.10

The cost varies based on:
- Number of searches (3-7)
- Length of search results
- Whether revision is triggered
- Number of prompt engineering iterations

**Note**: Upgrading to Claude Sonnet 4 for the Researcher agent provides significantly better research quality, tool use decisions, and synthesis at ~3-4x the cost of Haiku.

## Project Structure

```
research-agent/
├── src/
│   ├── agents/
│   │   ├── planner.py          # Creates research plans
│   │   ├── researcher.py       # Conducts autonomous research
│   │   ├── reviewer.py         # Evaluates report quality
│   │   └── prompt_engineer.py  # Enhances user queries
│   ├── utils/
│   │   ├── brave_search.py     # Brave Search API integration
│   │   ├── tavily_search.py    # Tavily Search API integration
│   │   ├── web_scraper.py      # Web content extraction
│   │   ├── output.py           # Report generation
│   │   └── prompts.py          # Agent system prompts
│   ├── orchestrator.py         # Workflow coordination
│   └── main.py                 # Main entry point
├── research_reports/           # Generated reports
├── example.py                  # Example usage script
├── requirements.txt            # Python dependencies
├── .env.example               # API key template
├── PLAN.md                    # Project roadmap
├── USAGE.md                   # Detailed usage guide
├── TECHNICAL_REPORT.md        # Architecture deep dive
└── README.md                  # This file
```

## Documentation

- **[USAGE.md](USAGE.md)** - Comprehensive usage guide with examples
- **[TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)** - Detailed technical architecture
- **[PLAN.md](PLAN.md)** - Project roadmap and future enhancements
- **[PROMPT_IMPROVEMENTS.md](PROMPT_IMPROVEMENTS.md)** - Quality enhancement details

## Troubleshooting

**"ModuleNotFoundError: No module named 'anthropic'"**
- Run: `pip install -r requirements.txt`

**"Error: API key not found"**
- Make sure `.env` file exists in the project root
- Verify API keys are correctly formatted in `.env`

**"OverloadedError: Error code: 529"**
- Anthropic's API is temporarily overloaded
- Wait 30-60 seconds and try again
- This is a temporary infrastructure issue, not a code problem

**"The prompt engineering phase isn't starting"**
- Ensure you have `OPENAI_API_KEY` in your `.env` file
- The Prompt Engineer agent requires GPT-4o

## Agentic AI Patterns Implemented

This project demonstrates four key agentic AI patterns from DeepLearning.AI's course:

- **Tool Use**: Agents autonomously use search and scraping tools
- **Planning**: Planner creates structured research strategies
- **Reflection**: Reviewer provides feedback for improvement
- **Multi-Agent Collaboration**: Sequential handoff with context preservation

## Future Enhancements

See [PLAN.md](PLAN.md) for the full roadmap. Planned features include:

- MCP server integration for tool exposure
- Fact-checking agent
- Parallel search execution
- Code execution sandbox
- Multi-language support
- Evaluation framework with benchmarks

## License

MIT License

## Acknowledgments

Built while learning agentic AI patterns from DeepLearning.AI's course on Model Context Protocol (MCP) and multi-agent systems.
