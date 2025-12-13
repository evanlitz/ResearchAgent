# Research Agent Project Plan

## Project Overview

**Name**: research-agent

**Purpose**: A multi-agent AI system that conducts web research on any topic, providing comprehensive summaries with important details and sources. The agent is semi-autonomous and uses the reflection pattern to ensure quality output.

**Key Features**:
- General web research on any topic
- Real-time information (news, sports scores, current events)
- Automated web search and content extraction
- Quality assurance through reflection
- Outputs saved as both Markdown (human-readable) and JSON (structured)

---

## Architecture

### Multi-Agent Design (3 Agents - Sequential Pattern)

```
User Query
    ↓
[Planner Agent] → Creates research plan + search queries
    ↓
[Researcher Agent] → Executes searches, gathers & synthesizes info
    ↓
[Reviewer Agent] → Critiques quality, identifies gaps
    ↓
[Researcher Agent] → 1 iteration of improvements (if needed)
    ↓
Final Output (Markdown + JSON)
```

### Agent Roles & Responsibilities

#### 1. Planner Agent
**Model**: Claude Sonnet 3.5
- **Input**: User's research topic/question
- **Responsibilities**:
  - Analyze the research request
  - Create a research outline (topics to cover)
  - Generate a list of search queries to execute
- **Output**: Research plan (outline + queries)
- **Agentic Pattern**: Planning

#### 2. Researcher Agent
**Model**: Claude Sonnet 4 (optimized for agentic workflows) ✓ UPGRADED
- **Input**: Research plan from Planner
- **Responsibilities**:
  - Execute web searches (min 3, max 7 searches)
  - Browse/scrape web pages as needed
  - Extract important information and details
  - Synthesize findings into comprehensive summary
  - Semi-autonomous decision making on number of searches needed
- **Output**: Research report draft with sources
- **Agentic Patterns**: Tool Use, Semi-autonomous planning

#### 3. Reviewer Agent
**Model**: GPT-4o (strong at critical evaluation)
- **Input**: Research report draft from Researcher
- **Responsibilities**:
  - Evaluate research quality and completeness
  - Check coverage of important topics
  - Identify gaps or missing information
  - Provide specific feedback and improvement suggestions
  - Assign quality score
- **Output**: Review feedback + quality score
- **Agentic Pattern**: Reflection

### Iteration Flow
- If Reviewer score is low OR identifies critical gaps:
  - Researcher performs 1 additional iteration
  - Incorporates Reviewer feedback
  - Produces final report
- Maximum 1 iteration for now (can expand later)

---

## Technology Stack

### Agent Framework
- **Claude Agent SDK** (Python)
- Anthropic API (Claude models)
- OpenAI API (GPT-4o for Reviewer)

### MCP Servers (Model Context Protocol)

#### 1. Omnisearch MCP
- **Purpose**: Unified web search across multiple engines
- **Includes**: Tavily, Brave Search, Exa, and others
- **Usage**: Primary search tool for Researcher Agent
- **Repository**: https://github.com/spences10/mcp-omnisearch

#### 2. Puppeteer MCP
- **Purpose**: Browser automation and web scraping
- **Provider**: Anthropic (official)
- **Usage**: Deep content extraction when search snippets insufficient
- **Type**: Node.js based

#### 3. Firecrawl (Optional - if needed)
- **Purpose**: Fast web content extraction
- **Performance**: 7 sec avg, 83% accuracy
- **Usage**: Fallback or alternative to Puppeteer for simpler extractions

### Output Storage
- **Markdown files**: Human-readable research reports
  - Location: `./research_reports/YYYYMMDD_HHMMSS_topic.md`
- **JSON files**: Structured data with metadata
  - Location: `./research_reports/YYYYMMDD_HHMMSS_topic.json`

### No Code Execution (for now)
- Starting without code execution capabilities
- Can add later if needed for data analysis or visualization

---

## Model Selection Rationale

| Agent | Model | Why? |
|-------|-------|------|
| Planner | Claude 3 Haiku | Fast, cost-effective for structured planning |
| Researcher | Claude Sonnet 4 ✓ | Optimized for agentic workflows, superior tool use capabilities |
| Reviewer | GPT-4o | Strong critical evaluation, direct feedback, different perspective |

**Cost Optimization**:
- Using Haiku for Planner keeps planning costs minimal (~$0.001/report)
- Sonnet 4 for Researcher provides best-in-class agentic performance (~$0.09/report)
- GPT-4o for Reviewer provides model diversity and strong critique (~$0.02/report)
- Total: ~$0.10-$0.25 per research report

---

## Key Design Patterns (from DeepLearning.AI Course)

### 1. Reflection Pattern ✓
- Reviewer Agent critiques Researcher output
- Researcher iterates based on feedback (1 iteration)
- Improves quality beyond single-pass generation

### 2. Tool Use Pattern ✓
- Omnisearch MCP for web searches
- Puppeteer MCP for browser automation
- LLM decides when to use which tool
- External feedback loop (search results inform next actions)

### 3. Planning Pattern ✓
- Planner Agent creates structured research plan
- Semi-autonomous: Researcher chooses number of searches (3-7)
- Human defines overall workflow, agents make tactical decisions

### 4. Multi-Agent Collaboration ✓
- 3 specialized agents with distinct roles
- Sequential handoff pattern (Planner → Researcher → Reviewer)
- Each agent focuses on what it does best

---

## Autonomy Level

**Semi-Autonomous** (from course Module 1):
- ✓ All tools are predefined (Omnisearch, Puppeteer)
- ✓ Workflow steps are predetermined (Plan → Research → Review)
- ✓ Agents make decisions within constraints:
  - Researcher chooses number of searches (3-7)
  - Researcher decides which search engine to use via Omnisearch
  - Researcher decides whether to scrape pages or use search snippets
- ✗ Agents cannot create new tools
- ✗ Agents cannot change workflow structure

---

## Search Constraints

### Researcher Agent Search Limits
- **Minimum**: 3 searches (ensures adequate coverage)
- **Maximum**: 7 searches (prevents excessive token usage)
- **Decision criteria**: Agent evaluates:
  - Complexity of research topic
  - Quality of initial search results
  - Coverage of plan outline topics
  - Diminishing returns from additional searches

### Token Usage Management
- Search limit prevents context explosion
- Using Sonnet 3.5 (not Opus) for Planner
- Structured outputs minimize token waste
- Iteration cap (1) prevents runaway costs

---

## Implementation Phases

### Phase 1: Setup & MCP Configuration
- [ ] Install Claude Agent SDK
- [ ] Set up Anthropic API keys
- [ ] Set up OpenAI API keys
- [ ] Install and configure Omnisearch MCP server
- [ ] Install and configure Puppeteer MCP server
- [ ] Create project structure

### Phase 2: Agent Development
- [ ] Build Planner Agent (Claude Sonnet 3.5)
- [ ] Build Researcher Agent (Claude Sonnet 4)
- [ ] Build Reviewer Agent (GPT-4o)
- [ ] Implement agent orchestration (sequential handoff)

### Phase 3: Tool Integration
- [ ] Integrate Omnisearch MCP with Researcher
- [ ] Integrate Puppeteer MCP with Researcher
- [ ] Implement search limit logic (min 3, max 7)
- [ ] Test tool usage decisions

### Phase 4: Output Generation
- [ ] Implement Markdown report generation
- [ ] Implement JSON data structure
- [ ] Create output folder and file naming system
- [ ] Add source tracking and citations

### Phase 5: Reflection & Iteration
- [ ] Implement Reviewer feedback loop
- [ ] Implement Researcher iteration logic
- [ ] Test quality improvement from reflection
- [ ] Set iteration limits (max 1 for now)

### Phase 6: Testing & Refinement
- [ ] Test with simple queries (e.g., "What is quantum computing?")
- [ ] Test with current events (e.g., "Latest AI developments")
- [ ] Test with sports scores/news
- [ ] Analyze failure modes
- [ ] Refine prompts based on errors

### Phase 7 (Future): Evaluation Framework
- [ ] Build objective evals (source quality, coverage)
- [ ] Build subjective evals (LLM-as-judge with rubric)
- [ ] Track performance metrics over time

---

## Project Structure

```
research-agent/
├── README.md
├── PLAN.md (this file)
├── requirements.txt
├── .env.example
├── .env (API keys - gitignored)
├── src/
│   ├── __init__.py
│   ├── main.py (entry point)
│   ├── orchestrator.py (agent coordination)
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── planner.py (Planner Agent)
│   │   ├── researcher.py (Researcher Agent)
│   │   └── reviewer.py (Reviewer Agent)
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── omnisearch.py (Omnisearch integration)
│   │   └── puppeteer.py (Puppeteer integration)
│   └── utils/
│       ├── __init__.py
│       ├── output.py (Markdown/JSON generation)
│       └── prompts.py (Agent prompt templates)
├── research_reports/ (output folder)
└── tests/
    └── test_agents.py
```

---

## Usage Example

```python
from src.main import ResearchAgent

# Initialize agent
agent = ResearchAgent()

# Run research
result = agent.research("What are the latest breakthroughs in fusion energy?")

# Outputs:
# - ./research_reports/20251203_153022_fusion_energy.md
# - ./research_reports/20251203_153022_fusion_energy.json

print(f"Research completed! Quality score: {result['quality_score']}/10")
print(f"Report saved to: {result['markdown_path']}")
```

---

## Success Criteria

### MVP Success (Phase 6 complete)
- ✓ Agent can research general web topics
- ✓ Agent can fetch current events/sports scores
- ✓ Outputs comprehensive summaries with important details
- ✓ Includes sources (no need for clickable links)
- ✓ Reviewer provides meaningful feedback
- ✓ 1 iteration improves report quality
- ✓ Outputs saved as Markdown + JSON
- ✓ API key validation on startup
- ✓ Cost tracking and display
- ✓ Retry logic for failed requests

### Quality Metrics (Future)
- Source diversity (uses multiple search engines)
- Coverage completeness (addresses all plan topics)
- Important detail inclusion (not just generic info)
- Citation quality (clear attribution)
- Reflection impact (iteration improves score)

---

## Production Features

### Reliability
- ✓ **API Key Validation**: Validates all required keys on startup, fails fast with clear error messages
- ✓ **Retry Logic**: Automatic retry with exponential backoff for transient failures
  - API calls: 3 retries
  - Web searches: 3 retries
  - Web scraping: 2 retries
- ✓ **Cost Tracking**: Automatic token usage tracking and cost calculation
  - Per-model breakdown
  - Total cost display
  - Displayed at end of each research session

## Future Enhancements (Out of Scope for MVP)

1. **Code Execution Tool**
   - For data analysis and visualization
   - Comparing statistics across sources
   - Processing structured data

2. **Multiple Iterations**
   - Currently capped at 1
   - Could allow 2-3 with quality thresholds

3. **Parallel Agent Execution**
   - Currently sequential
   - Could parallelize multiple searches

4. **Evaluation Framework**
   - Automated quality scoring
   - A/B testing of prompts
   - Performance tracking over time

5. **Advanced Autonomy**
   - Agent-created tools
   - Dynamic workflow adjustment
   - Self-directed research paths

6. **User Interaction**
   - Mid-research questions to user
   - Clarification requests
   - Progressive report sharing

---

## Notes from DeepLearning.AI Course

### Key Takeaways Applied:
1. **Start simple, iterate** (Module 1): Build MVP, inspect outputs, find errors
2. **External feedback > reflection alone** (Module 2): Using actual search results, not just LLM re-reading
3. **Tool use is powerful** (Module 3): Omnisearch + Puppeteer unlock real-time web data
4. **MCP reduces integration work** (Module 3): M + N instead of M × N
5. **Eval after observing failures** (Module 4): Will add evals after seeing error patterns

### Course Patterns Implemented:
- ✓ Agentic workflow (multi-step process)
- ✓ Reflection design pattern
- ✓ Tool use design pattern
- ✓ Planning design pattern
- ✓ Multi-agent collaboration
- ✓ Semi-autonomous decision making
- ✓ External feedback loops (search results)
- ✓ MCP for tool integration

---

## API Keys Required

```bash
# .env file
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
# Omnisearch may require individual search engine API keys:
# TAVILY_API_KEY=tvly-...
# BRAVE_API_KEY=...
# EXA_API_KEY=...
```

---

## Questions for Later Consideration

1. Should Reviewer be allowed to reject research outright (force restart)?
2. What quality score threshold triggers iteration? (e.g., < 7/10)
3. Should we track token usage and costs per research task?
4. How to handle controversial topics where sources conflict?
5. Should there be a fact-checking agent as well?

---

**Last Updated**: 2025-12-03

**Status**: Planning Complete → Ready for Implementation
