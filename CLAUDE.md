# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PJJ Tax & Legal is a multi-agent Vietnamese tax advisory system. It uses constraint-based search over a curated database of 3,400+ tax documents and past advisory memoranda to produce citation-backed KPMG-style professional responses.

**LLM Backend:** Google Gemini (`gemini-flash-latest`) via `google-generativeai` SDK

## Commands

```bash
# Install (development mode)
pip install -e .

# Run the Streamlit application (stable)
streamlit run apps/tax_assistant.py

# Run the Reflex application (new frontend, WIP)
cd apps/reflex_app && reflex run

# Verify package imports
python -c "from pjj_tax_legal.agent import Agent; print('OK')"
python -c "from pjj_tax_legal.orchestrator import TaxOrchestrator; print('OK')"

# Format code
black src/

# View recent logs (Windows)
Get-Content logs/tax_app.log -Tail 100

# View recent logs (Unix)
tail -100 logs/tax_app.log
```

## Environment

Environment variables (`.env` file):
```
GOOGLE_API_KEY=your-gemini-api-key
```

The LLM provider (`src/pjj_tax_legal/utils/llm_provider.py`) uses a singleton pattern to initialize the Gemini model once.

## Architecture

### Two-Layer System

1. **Agent Layer** (`src/pjj_tax_legal/agent/`)
   - `Agent` class: Core LLM agent with chat loop and sandboxed Python execution
   - `Agent.chat()`: Full MemAgent loop with Python tool execution
   - `Agent.generate_text()`: Direct LLM call without tool loop (for synthesis tasks)
   - `Agent.generate_response()`: Backward-compatible wrapper returning string
   - Model calls via `model.py` using Gemini streaming API through Vertex AI

2. **Orchestrator Layer** (`src/pjj_tax_legal/orchestrator/`)
   - `TaxOrchestrator`: Master coordinator for 6-step tax workflow
   - `TaxPlanningSession`: Single source of truth for all workflow state
   - 5 specialized agents inheriting from `BaseAgent`:
     - `RequestCategorizer` (Step 1): Maps questions to tax categories
     - `TaxResponseSearcher` (Step 2): Hybrid search in `past_responses/`
     - `FileRecommender` (Step 4): MemAgent search in `tax_database/`
     - `TaxResponseCompiler` (Step 5): Synthesizes professional memorandum
     - `CitationTracker` (Step 6): Embeds source citations

### 6-Step Workflow

| Step | Agent | Purpose | User Boundary |
|------|-------|---------|---------------|
| 1 | RequestCategorizer | Classify into tax categories | User confirms categories |
| 2 | TaxResponseSearcher | Search past advisory memoranda | - |
| 3 | - | User selects past responses | User selection |
| 4 | FileRecommender | Search tax database | - |
| 5 | TaxResponseCompiler | Synthesize memorandum | User selects documents first |
| 6 | CitationTracker | Embed citations | User approves final response |

### Hybrid Search Architecture (Step 2 & 4)

The search agents use a hybrid approach for reliability:
1. **Deterministic**: Read all files in category directories
2. **Semantic**: Use Gemini to extract keywords from query (with deterministic fallback)
3. **Deterministic**: Filter files containing keywords
4. **Deterministic**: Extract relevant paragraphs from matching files

This prevents truncation issues from pure LLM-based search.

### Constraint Boundary Pattern

The system enforces "constraint boundaries" to prevent hallucinations:
- Each agent operates within defined directory boundaries
- User approves categories (Step 1) and document selections (Step 5) before synthesis
- Final responses cite ONLY from user-selected documents
- `TaxPlanningSession` is the single source of truth for all workflow state

### Data Structure

```
data/tax_legal/
├── past_responses/    # Curated advisory memoranda (18 category subdirectories)
├── tax_database/      # 3,400+ Vietnamese tax regulations (18 category subdirectories)
├── tax-database-index.json
└── users/             # Session storage
```

Category directories use numbered prefixes: `01_CIT`, `02_VAT`, `03_Customs`, etc.

### Package Imports

```python
from pjj_tax_legal.agent import Agent
from pjj_tax_legal.orchestrator import TaxOrchestrator
from pjj_tax_legal.orchestrator.base import BaseAgent, AgentResult
```

## Key Design Patterns

- **Hybrid Search**: Combines deterministic file I/O with Gemini semantic understanding for reliable results
- **Human-in-the-loop**: User confirms categories (Step 1→2) and documents (Step 5→6) before synthesis
- **Single save point**: Only `TaxOrchestrator.save_approved_response()` persists approved responses
- **Session recovery**: `TaxPlanningSession` serialized to disk after each step for Streamlit reset recovery
- **Streaming responses**: Gemini API uses streaming for large outputs to avoid timeouts

## Logging

Centralized logging in `src/pjj_tax_legal/agent/logging_config.py`:
- Log file: `logs/tax_app.log` (10MB rotation, 7 backups)
- Format: `[TIMESTAMP] [LEVEL] [MODULE.FUNCTION] Message`
- Use `get_logger(__name__)` in new modules

## Tax Categories

18 categories with numbered directory prefixes:
CIT, VAT, Customs, PIT, DTA, Transfer Pricing, FCT, Tax Administration, Excise Tax, Natural Resources, Draft Regulations, Capital Gains, Environmental Tax, Immigration, E-Commerce, Business Support, General Policies, Miscellaneous

## Frontends

Two UI options in `apps/`:
- **Streamlit** (`apps/tax_assistant.py`): Stable, production-ready
- **Reflex** (`apps/reflex_app/`): New frontend, work-in-progress. State managed in `state.py`, UI components in `components/` directory with one file per workflow step.

## Important Implementation Notes

- **No pytest suite**: Test files in root (`test_*.py`) are ad-hoc verification scripts, not a formal test suite
- **Windows development**: Project developed on Windows (CYGWIN environment). Use PowerShell equivalents for Unix commands (e.g., `Get-Content` instead of `tail`)
- **Model configuration**: The actual model used is set in `llm_provider.py` (currently `gemini-flash-latest`), not in `settings.py`
