# PJJ Tax & Legal System Documentation

## Comprehensive Technical Guide for New Developers

**Version:** 1.0
**Last Updated:** December 2024
**Project:** PJJ Tax & Legal - Multi-Agent Vietnamese Tax Advisory System

---

# Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Architecture Overview](#2-system-architecture-overview)
3. [Technology Stack](#3-technology-stack)
4. [Installation & Setup](#4-installation--setup)
5. [Agent Layer Deep Dive](#5-agent-layer-deep-dive)
6. [Orchestrator Layer Deep Dive](#6-orchestrator-layer-deep-dive)
7. [The 6-Step Tax Workflow](#7-the-6-step-tax-workflow)
8. [Data Architecture](#8-data-architecture)
9. [Search Architecture (Hybrid Search)](#9-search-architecture-hybrid-search)
10. [Frontend Applications](#10-frontend-applications)
11. [Key Design Patterns](#11-key-design-patterns)
12. [Configuration & Settings](#12-configuration--settings)
13. [Error Handling & Logging](#13-error-handling--logging)
14. [Common Operations & Workflows](#14-common-operations--workflows)
15. [Troubleshooting Guide](#15-troubleshooting-guide)
16. [Appendix: File Reference](#16-appendix-file-reference)

---

# 1. Executive Summary

## What This System Does

PJJ Tax & Legal is a **multi-agent Vietnamese tax advisory system** designed to produce professional, citation-backed tax memoranda in the style of KPMG advisory documents. The system:

- Accepts tax questions from users
- Categorizes questions into relevant tax domains (CIT, VAT, Transfer Pricing, etc.)
- Searches a curated database of **3,400+ Vietnamese tax regulations**
- Searches past approved advisory responses for similar cases
- Synthesizes professional KPMG-style tax memoranda
- Embeds accurate citations to source documents

## Core Philosophy

The system is built on the principle of **constraint-based search** to prevent hallucinations:

1. **Human-in-the-loop**: Users approve categories and document selections before synthesis
2. **Source-only synthesis**: Generated responses cite ONLY from user-approved documents
3. **Deterministic reliability**: Hybrid search combines LLM understanding with deterministic file I/O

## LLM Backend

The system uses **Google Gemini** (`gemini-pro-latest`) via **Vertex AI** for all LLM operations.

---

# 2. System Architecture Overview

## Two-Layer Architecture

```
+------------------------------------------------------------------+
|                        FRONTEND LAYER                             |
|    +------------------+        +--------------------+             |
|    | Streamlit App    |        | Reflex App (WIP)   |             |
|    | (Production)     |        | (Development)      |             |
|    +--------+---------+        +----------+---------+             |
+-------------|---------------------------- | ----------------------+
              |                             |
              v                             v
+------------------------------------------------------------------+
|                     ORCHESTRATOR LAYER                            |
|                                                                   |
|    +--------------------------------------------------------+    |
|    |              TaxOrchestrator                            |    |
|    |  (Master coordinator for 6-step workflow)               |    |
|    +--------------------------------------------------------+    |
|           |         |         |         |         |               |
|           v         v         v         v         v               |
|    +----------+ +-------+ +--------+ +--------+ +-------+         |
|    | Request  | | Tax   | | File   | | Tax    | |Citation|        |
|    |Categorizer| |Response| |Recomm. | |Response| |Tracker |       |
|    | (Step 1) | |Searcher| |(Step 4)| |Compiler| |(Step 6)|       |
|    +----------+ |(Step 2)| +--------+ |(Step 5)| +-------+        |
|                 +-------+             +--------+                  |
+------------------------------------------------------------------+
              |
              v
+------------------------------------------------------------------+
|                        AGENT LAYER                                |
|                                                                   |
|    +--------------------------------------------------------+    |
|    |                     Agent Class                         |    |
|    |  - chat(): Full tool loop with Python execution         |    |
|    |  - generate_text(): Direct LLM call (no tool loop)      |    |
|    |  - generate_response(): Backward-compatible wrapper     |    |
|    +--------------------------------------------------------+    |
|           |                                                       |
|           v                                                       |
|    +--------------------------------------------------------+    |
|    |              Gemini API (via Vertex AI)                 |    |
|    |              Model: gemini-pro-latest                   |    |
|    +--------------------------------------------------------+    |
+------------------------------------------------------------------+
              |
              v
+------------------------------------------------------------------+
|                        DATA LAYER                                 |
|                                                                   |
|    data/tax_legal/                                               |
|    +-- past_responses/     (Curated advisory memoranda)          |
|    |   +-- 01_CIT/                                               |
|    |   +-- 02_VAT/                                               |
|    |   +-- ... (18 categories)                                   |
|    +-- tax_database/       (3,400+ tax regulations)              |
|    |   +-- 01_CIT/                                               |
|    |   +-- 02_VAT/                                               |
|    |   +-- ... (18 categories)                                   |
|    +-- users/              (Session storage)                     |
|    +-- tax-database-index.json                                   |
+------------------------------------------------------------------+
```

## Key Architectural Principles

### 1. Constraint Boundaries
Every agent operates within defined boundaries:
- Categories confirmed by user constrain which directories are searched
- Selected documents constrain what content is used for synthesis
- No agent can autonomously expand its search scope

### 2. Single Source of Truth
- `TaxPlanningSession` holds all workflow state
- Session is serialized to disk after each step for Streamlit recovery
- Only `save_approved_response()` can persist final responses

### 3. Hybrid Search
Combines deterministic file I/O with LLM semantic understanding:
- Prevents truncation issues from pure LLM-based search
- Provides reliable, reproducible results

---

# 3. Technology Stack

## Core Technologies

| Component | Technology | Version |
|-----------|------------|---------|
| LLM Backend | Google Gemini via Vertex AI | gemini-pro-latest |
| Python | Python | >= 3.10 |
| Data Validation | Pydantic | >= 2.0.0 |
| Frontend (Stable) | Streamlit | >= 1.28.0 |
| Frontend (WIP) | Reflex | Latest |
| Cloud Platform | Google Cloud Platform | - |

## Python Dependencies

```toml
[project]
dependencies = [
    "streamlit>=1.28.0",
    "pydantic>=2.0.0",
    "google-generativeai",
    "google-cloud-aiplatform",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
]
```

## Google Cloud Configuration

- **Project ID**: `gen-lang-client-0209516002`
- **Location**: `us-central1`
- **Authentication**: `gcloud auth application-default login` or service account

---

# 4. Installation & Setup

## Prerequisites

1. Python 3.10 or higher
2. Google Cloud SDK installed
3. Access to the GCP project `gen-lang-client-0209516002`

## Installation Steps

### Step 1: Clone and Install

```bash
# Clone the repository
git clone <repository-url>
cd pjj-tax-legal

# Install in development mode
pip install -e .
```

### Step 2: Authenticate with Google Cloud

```bash
# Option A: Application Default Credentials (development)
gcloud auth application-default login

# Option B: Service Account (production)
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

### Step 3: Verify Installation

```bash
# Test imports
python -c "from pjj_tax_legal.agent import Agent; print('Agent OK')"
python -c "from pjj_tax_legal.orchestrator import TaxOrchestrator; print('Orchestrator OK')"
```

### Step 4: Verify Data Directory

Ensure the data directory exists with the required structure:

```
data/tax_legal/
├── past_responses/    # Should contain 18 category subdirectories
├── tax_database/      # Should contain 18 category subdirectories
├── tax-database-index.json
└── users/             # Created automatically for session storage
```

### Step 5: Run the Application

```bash
# Run Streamlit (stable, production-ready)
streamlit run apps/tax_assistant.py

# Run Reflex (work-in-progress)
cd apps/reflex_app && reflex run
```

---

# 5. Agent Layer Deep Dive

## Location
`src/pjj_tax_legal/agent/`

## Core Files

| File | Purpose |
|------|---------|
| `agent.py` | Main Agent class with chat loop and LLM interaction |
| `model.py` | Gemini API client and streaming response handling |
| `engine.py` | Sandboxed Python code execution |
| `tools.py` | Memory tools (read_file, list_files, etc.) |
| `schemas.py` | Pydantic models for messages and responses |
| `settings.py` | Configuration constants |
| `utils.py` | Helper functions for prompt loading, code extraction |
| `logging_config.py` | Logging setup and utilities |
| `system_prompt.txt` | Base system prompt for the agent |

## The Agent Class

### Location
`src/pjj_tax_legal/agent/agent.py`

### Constructor

```python
class Agent:
    def __init__(
        self,
        max_tool_turns: int = MAX_TOOL_TURNS,  # Default: 20
        memory_path: str = None,
        model: str = None,
        predetermined_memory_path: bool = False,
        **kwargs  # Backward compatibility
    ):
```

**Parameters:**
- `max_tool_turns`: Maximum iterations of the tool loop (prevents infinite loops)
- `memory_path`: Path to the memory directory for file operations
- `model`: Model identifier (uses default Gemini if not specified)
- `predetermined_memory_path`: If True, prepends "memory/" to the path

### Key Methods

#### `chat(message: str) -> AgentResponse`

The main entry point for conversational interaction. This method:

1. Adds user message to conversation history
2. Calls Gemini API for response
3. Extracts thoughts, reply, and Python code from response
4. If Python code exists, executes it in sandboxed environment
5. Loops until a reply is generated or max_tool_turns is reached

**Flow:**
```
User Message
     |
     v
+--------------------+
| Add to history     |
+--------------------+
     |
     v
+--------------------+
| Call Gemini API    |
+--------------------+
     |
     v
+--------------------+
| Extract parts:     |
| - thoughts         |
| - reply            |
| - python_code      |
+--------------------+
     |
     v
+--------------------+     +--------------------+
| Has Python code? --|---->| Execute sandboxed  |
+--------------------+     +--------------------+
     |                            |
     v                            v
+--------------------+     +--------------------+
| Has reply?         |     | Format results     |
+--------------------+     +--------------------+
     |                            |
     | Yes                        |
     v                            v
+--------------------+     +--------------------+
| Return response    |<----| Loop continues     |
+--------------------+     +--------------------+
```

#### `generate_text(prompt: str, system_prompt: str = None) -> str`

Direct LLM call **WITHOUT** the tool loop. Used for synthesis tasks where you don't want tool execution to interfere.

**Use cases:**
- Generating KPMG memos (TaxResponseCompiler)
- Any task requiring pure text generation

```python
# Example: Direct generation
response = agent.generate_text(
    prompt="Summarize these tax regulations...",
    system_prompt="You are a senior tax advisor at KPMG Vietnam."
)
```

#### `generate_response(prompt: str) -> str`

Backward-compatible wrapper around `chat()`. Returns just the reply text (or thoughts if reply is empty).

```python
# Used by specialized agents like RequestCategorizer
response = agent.generate_response("Classify this tax question...")
```

## AgentResponse Schema

```python
@dataclass
class AgentResponse:
    thoughts: str           # Agent's internal reasoning
    reply: str              # Response to show the user
    python_block: str       # Executed Python code (if any)
    execution_results: dict # Results from code execution
```

## Model Layer

### Location
`src/pjj_tax_legal/agent/model.py`

### Key Functions

#### `create_gemini_client()`

Creates a Gemini client configured for Vertex AI:

```python
def create_gemini_client():
    vertexai.init(project="gen-lang-client-0209516002", location="us-central1")
    client = genai.GenerativeModel(model_name=GEMINI_MODEL)
    return client
```

#### `get_model_response(...) -> str`

Handles the actual API call with streaming:

```python
def get_model_response(
    messages: Optional[list[ChatMessage]] = None,
    message: Optional[str] = None,
    system_prompt: Optional[str] = None,
    client: Optional[genai.GenerativeModel] = None,
) -> str:
```

**Key features:**
- Streaming enabled for large outputs (prevents timeouts)
- Converts messages to Gemini format (user/model roles)
- Handles system prompts via `system_instruction`
- Returns concatenated response from all chunks

## Sandboxed Execution

### Location
`src/pjj_tax_legal/agent/engine.py`

When the Agent generates Python code, it's executed in a sandboxed environment:

1. Code runs with restricted imports (only tools from `tools.py`)
2. File operations are constrained to `memory_path`
3. Execution has a timeout (default: 20 seconds)
4. Results are captured in a dictionary

## Memory Tools

### Location
`src/pjj_tax_legal/agent/tools.py`

These functions are available to LLM-generated code:

| Function | Purpose |
|----------|---------|
| `read_file(path)` | Read file content |
| `list_files()` | List current directory contents |
| `create_file(path, content)` | Create a new file |
| `update_file(path, old, new)` | Find and replace content |
| `delete_file(path)` | Delete a file |
| `check_if_file_exists(path)` | Check file existence |
| `check_if_dir_exists(path)` | Check directory existence |
| `get_size(path)` | Get file/directory size |
| `go_to_link(link)` | Follow Obsidian-style links |

**Note:** `create_dir` is disabled to prevent agents from creating unwanted directories during search.

---

# 6. Orchestrator Layer Deep Dive

## Location
`src/pjj_tax_legal/orchestrator/`

## Directory Structure

```
orchestrator/
├── __init__.py           # Exports TaxOrchestrator
├── base/
│   ├── __init__.py       # Exports BaseAgent, AgentResult
│   └── base_agent.py     # Base class for all agents
└── tax_workflow/
    ├── __init__.py       # Exports workflow components
    ├── orchestrator.py   # TaxOrchestrator class
    ├── planner.py        # RequestCategorizer (Step 1)
    ├── searcher.py       # TaxResponseSearcher (Step 2)
    ├── recommender.py    # FileRecommender (Step 4)
    ├── compiler.py       # TaxResponseCompiler (Step 5)
    └── tracker.py        # CitationTracker (Step 6b)
```

## BaseAgent Class

### Location
`src/pjj_tax_legal/orchestrator/base/base_agent.py`

All specialized agents inherit from `BaseAgent`:

```python
class BaseAgent:
    def __init__(self, agent: Agent, memory_path: Path):
        self.agent = agent
        self.memory_path = memory_path
        self.agent_type = self.__class__.__name__

    def _log_agent_action(self, action: str, result: AgentResult):
        """Log to coordination file for audit trail"""

    def _wrap_result(self, success: bool, output: str, metadata: Dict) -> AgentResult:
        """Standard result wrapping"""

    def _handle_error(self, action: str, error: Exception) -> AgentResult:
        """Consistent error handling"""
```

### AgentResult Dataclass

```python
@dataclass
class AgentResult:
    success: bool           # Did the operation succeed?
    output: Any             # The result (text, dict, list, etc.)
    metadata: Dict[str, Any]# Additional info (timing, counts, etc.)
    timestamp: str          # ISO format timestamp
    error: str = ""         # Error message if failed
    deliverables: Any = None# For future executor pattern
```

## TaxOrchestrator

### Location
`src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py`

The master coordinator for the 6-step workflow.

### Constructor

```python
class TaxOrchestrator(BaseAgent):
    def __init__(
        self,
        agent: Agent,
        memory_path: Path,      # Primary data directory (data/tax_legal/)
        runtime_path: Optional[Path] = None  # Session storage location
    ):
```

### Key Components

On initialization, TaxOrchestrator creates 5 specialized agents:

```python
self.request_categorizer = RequestCategorizer(agent, memory_path)  # Step 1
self.response_searcher = TaxResponseSearcher(agent, memory_path)   # Step 2
self.file_recommender = FileRecommender(agent, memory_path)        # Step 4
self.response_compiler = TaxResponseCompiler(agent, memory_path)   # Step 5
self.citation_tracker = CitationTracker(agent, memory_path)        # Step 6b
```

### Main Entry Point: `run_workflow()`

```python
def run_workflow(
    self,
    request: str,                           # User's tax question
    session_id: str,                        # Unique session ID
    user_id: str,                           # User identifier
    step: int = 1,                          # Which step to execute
    confirmed_categories: Optional[List[str]] = None,
    selected_documents: Optional[List[str]] = None,
    selected_file_contents: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
```

**Return format:**
```python
{
    "success": bool,
    "step": int,
    "output": Any,           # Step-specific output
    "session_state": Dict,   # Full session state
    "metadata": Dict,        # Processing metadata
    "next_step": int,        # What step comes next
    "error": str             # Error message if failed
}
```

## TaxPlanningSession

The single source of truth for workflow state:

```python
class TaxPlanningSession:
    # Session identifiers
    session_id: str
    user_id: str
    created_at: str

    # Original request (immutable)
    original_request: str

    # Step 1: Categorization
    suggested_categories: List[str]
    confirmed_categories: List[str]  # USER BOUNDARY

    # Step 2: Past response search
    past_responses_found: List[Dict]
    selected_past_response: Optional[Dict]  # USER BOUNDARY

    # Step 4: Document search
    documents_found: List[Dict]
    selected_documents: List[str]  # USER BOUNDARY
    selected_file_contents: Dict[str, str]

    # Step 6: Synthesis
    synthesized_response: str
    response_with_citations: str
    citations: List[Dict]

    # Approval
    approval_status: str  # pending | approved | rejected
    current_step: int
```

## Specialized Agents

### 1. RequestCategorizer (Step 1)

**Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/planner.py`

**Purpose:** Analyze tax requests and suggest relevant categories.

**No MemAgent search** - Uses keyword detection + Gemini classification only.

**Categories available:**
- CIT (Corporate Income Tax)
- VAT (Value Added Tax)
- Transfer Pricing
- PIT (Personal Income Tax)
- FCT (Foreign Contractor Tax)
- DTA (Double Taxation Agreements)
- Customs
- Excise Tax
- Environmental Tax
- Capital Gains

**Algorithm:**
1. Keyword-based classification (60% weight)
2. Gemini-based classification (40% weight)
3. Combine scores
4. Return categories above 0.3 threshold

### 2. TaxResponseSearcher (Step 2)

**Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/searcher.py`

**Purpose:** Search past approved tax responses for similar cases.

**Search scope:** `past_responses/` directory ONLY

**Hybrid Search Algorithm:**
1. **Deterministic:** Read all files in category directories
2. **Semantic:** Use Gemini to extract keywords (with fallback)
3. **Deterministic:** Filter files containing keywords
4. **Deterministic:** Extract relevant paragraphs

### 3. FileRecommender (Step 4)

**Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/recommender.py`

**Purpose:** Search tax database for relevant regulations.

**Search scope:** `tax_database/` directory ONLY

**Uses MemAgent pattern:**
1. Pre-flatten nested directories
2. Fresh Agent instance with max_tool_turns=1
3. Agent writes Python code (os.chdir + list_files + read_file)
4. Extract results from execution_results

**Fallbacks:**
1. Keyword search on filenames if MemAgent fails
2. "Safety net" to find all PDFs if nothing else works

### 4. TaxResponseCompiler (Step 5)

**Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/compiler.py`

**Purpose:** Synthesize KPMG-format tax memorandum.

**Critical Constraints:**
- Uses ONLY selected_file_contents
- NO external knowledge
- EVERY statement must cite a source document

**Uses `generate_text()`** for direct LLM call (no tool loop).

**Output format:** KPMG Memo with sections:
- Background Information
- Executive Summary
- Legal Basis
- Our Comments
- Recommendations
- Important Notes
- Source Documents Cited

### 5. CitationTracker (Step 6b)

**Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/tracker.py`

**Purpose:** Embed citations in the synthesized response.

**Process:**
1. Uses Gemini to map claims to source documents
2. Adds `[Source: filename]` citations
3. Extracts unique citations for summary

---

# 7. The 6-Step Tax Workflow

## Visual Overview

```
+--------+    +--------+    +--------+    +--------+    +--------+    +--------+
| Step 1 |    | Step 2 |    | Step 3 |    | Step 4 |    | Step 5 |    | Step 6 |
|--------|    |--------|    |--------|    |--------|    |--------|    |--------|
|Categorize|-->|Search  |-->|User    |-->|Search  |-->|User    |-->|Synthe- |
|Request   |   |Past    |   |Selects |   |Tax DB  |   |Selects |   |size &  |
|          |   |Responses   |Past    |   |        |   |Docs    |   |Cite    |
+--------+    +--------+    |Response|   +--------+    +--------+    +--------+
                            +--------+
     ^                          ^                          ^
     |                          |                          |
  [USER]                     [USER]                     [USER]
 Confirms                   Reviews                    Approves
 Categories                 Results                    Draft
```

## Step-by-Step Breakdown

### Step 1: Request Categorization

**Agent:** RequestCategorizer
**Input:** User's tax question
**Output:** List of suggested tax categories

**What happens:**
1. User submits tax question
2. Keyword-based analysis identifies potential categories
3. Gemini provides semantic classification
4. Scores are combined (60% keyword, 40% Gemini)
5. Categories above threshold (0.3) are suggested

**User Action Required:** Confirm or modify suggested categories

### Step 2: Past Response Search

**Agent:** TaxResponseSearcher
**Input:** Confirmed categories, original request
**Output:** List of similar past responses

**What happens:**
1. System reads all files in confirmed category directories
2. Gemini extracts semantic keywords from the request
3. Files containing keywords are filtered
4. Relevant paragraphs are extracted

**Search Scope:** ONLY `past_responses/` in confirmed categories

### Step 3: Past Response Review

**Agent:** None (UI step)
**Input:** List of past responses
**Output:** User-selected past responses

**What happens:**
1. User reviews past response content previews
2. User selects which responses to use as reference
3. System notes suggested files from past responses

**User Action Required:** Select relevant past responses

### Step 4: Tax Database Search

**Agent:** FileRecommender
**Input:** Confirmed categories, request, suggested files
**Output:** List of relevant tax regulations

**What happens:**
1. Pre-flatten nested category directories
2. MemAgent searches for relevant documents
3. Keywords extracted and matched against files
4. Fallback to filename search if needed

**Search Scope:** ONLY `tax_database/` in confirmed categories

### Step 5: Document Review & Selection

**Agent:** None (UI step)
**Input:** List of recommended documents
**Output:** User-selected documents and their contents

**What happens:**
1. User reviews document content previews
2. User selects which documents to use for synthesis
3. Full content is loaded for selected documents

**User Action Required:** Select source documents

### Step 6: Synthesis, Verification & Citation

**Agents:** TaxResponseCompiler, CitationTracker
**Input:** Selected documents, request, categories
**Output:** KPMG-format memorandum with citations

**Sub-steps:**

#### Step 6a: TaxResponseCompiler
- Synthesizes professional tax memorandum
- Uses ONLY selected document contents
- Follows KPMG memo format

#### Step 6b: CitationTracker
- Maps claims to source documents
- Embeds `[Source: filename]` citations
- Creates citation summary

**User Action Required:** Review and approve final draft

## Constraint Boundaries Summary

| Step | Constraint | Enforced By |
|------|------------|-------------|
| 1 | Classification only, no search | RequestCategorizer |
| 2 | Search ONLY past_responses/ | TaxResponseSearcher |
| 2 | ONLY confirmed categories | TaxResponseSearcher |
| 4 | Search ONLY tax_database/ | FileRecommender |
| 4 | ONLY confirmed categories | FileRecommender |
| 6 | Use ONLY selected documents | TaxResponseCompiler |
| 6 | Cite ONLY selected documents | CitationTracker |

---

# 8. Data Architecture

## Directory Structure

```
data/tax_legal/
├── past_responses/           # Curated advisory memoranda
│   ├── 01_CIT/
│   │   ├── memo_001.md
│   │   ├── memo_002.md
│   │   └── ...
│   ├── 02_VAT/
│   ├── 03_Customs/
│   ├── 04_PIT/
│   ├── 05_DTA/
│   ├── 06_Transfer_Pricing/
│   ├── 07_FCT/
│   ├── 08_Tax_Administration/
│   ├── 09_Excise_Tax_SST/
│   ├── 10_Natural_Resources_SHUI/
│   ├── 11_Draft_Regulations/
│   ├── 12_Capital_Gains_Tax_CGT/
│   ├── 13_Environmental_Protection_EPT/
│   ├── 14_Immigration_Work_Permits/
│   ├── 15_E_Commerce/
│   ├── 16_Business_Support_Measures/
│   ├── 17_General_Policies/
│   └── 18_Miscellaneous/
│
├── tax_database/             # 3,400+ Vietnamese tax regulations
│   ├── 01_CIT/
│   │   ├── CV 2018/          # Circular letters by year
│   │   │   ├── doc_001.md
│   │   │   └── ...
│   │   ├── CV 2019/
│   │   └── ...
│   ├── 02_VAT/
│   └── ... (same structure)
│
├── users/                    # Session storage
│   └── user/
│       └── sessions/
│           ├── {session_id}.json
│           └── ...
│
└── tax-database-index.json   # Index of all documents
```

## Category Mapping

| User-Friendly Name | Directory Name |
|-------------------|----------------|
| CIT | 01_CIT |
| VAT | 02_VAT |
| Customs | 03_Customs |
| PIT | 04_PIT |
| DTA | 05_DTA |
| Transfer Pricing | 06_Transfer_Pricing |
| FCT | 07_FCT |
| Tax Administration | 08_Tax_Administration |
| Excise Tax | 09_Excise_Tax_SST |
| Natural Resources | 10_Natural_Resources_SHUI |
| Draft Regulations | 11_Draft_Regulations |
| Capital Gains | 12_Capital_Gains_Tax_CGT |
| Environmental Tax | 13_Environmental_Protection_EPT |
| Immigration | 14_Immigration_Work_Permits |
| E-Commerce | 15_E_Commerce |
| Business Support | 16_Business_Support_Measures |
| General Policies | 17_General_Policies |
| Miscellaneous | 18_Miscellaneous |

## Document Format

Documents are stored as Markdown files with YAML frontmatter:

```markdown
---
title: VAT Treatment of Exported Software
date: 2023-05-15
categories: [VAT, E-Commerce]
document_type: Circular
regulation_number: CV 1234/2023
---

# Document Content

The actual content of the tax regulation or advisory memo...
```

## Session Storage Format

Sessions are stored as JSON files:

```json
{
    "session_id": "uuid-here",
    "user_id": "user",
    "created_at": "2024-12-29T10:00:00",
    "original_request": "What is the VAT treatment for...",
    "suggested_categories": ["VAT", "E-Commerce"],
    "confirmed_categories": ["VAT"],
    "past_responses_found": [...],
    "documents_found": [...],
    "selected_documents": ["doc1.md", "doc2.md"],
    "synthesized_response": "...",
    "current_step": 6
}
```

---

# 9. Search Architecture (Hybrid Search)

## Why Hybrid Search?

Pure LLM-based search has problems:
- Can truncate long documents
- May miss relevant content due to context limits
- Non-deterministic results

Hybrid search combines:
- **Deterministic file I/O** (reliable, complete)
- **LLM semantic understanding** (intelligent filtering)

## Hybrid Search Flow

```
              User Query
                  |
                  v
    +---------------------------+
    | Step 1: DETERMINISTIC     |
    | Read ALL files in category|
    | directories               |
    +---------------------------+
                  |
                  v
    +---------------------------+
    | Step 2: SEMANTIC          |
    | Gemini extracts keywords  |
    | from user query           |
    | (with deterministic       |
    |  fallback if fails)       |
    +---------------------------+
                  |
                  v
    +---------------------------+
    | Step 3: DETERMINISTIC     |
    | Filter files containing   |
    | keywords in content or    |
    | filename                  |
    +---------------------------+
                  |
                  v
    +---------------------------+
    | Step 4: DETERMINISTIC     |
    | Extract relevant          |
    | paragraphs from matching  |
    | files                     |
    +---------------------------+
                  |
                  v
              Results
```

## Keyword Extraction

### Gemini-based (Primary)

```python
prompt = (
    f"Extract the most relevant and specific search keywords from the "
    f"following tax-related query. Focus on tax types (e.g., VAT, CIT), "
    f"actions (e.g., export, import, transfer), and key subjects "
    f"(e.g., software, services, royalties). "
    f"Return a comma-separated list of keywords.\n\nQuery: \"{query}\""
)
```

### Deterministic Fallback

If Gemini fails, extract keywords using:
1. Remove stop words
2. Keep words > 3 characters
3. Prioritize known tax terms (vat, cit, pit, fct, etc.)
4. Check for multi-word terms (transfer pricing, foreign contractor, etc.)

## Paragraph Extraction

From matching files, extract relevant paragraphs:

```python
def _extract_relevant_paragraphs(content, keywords, max_chars=3000):
    paragraphs = content.split('\n\n')
    relevant = []

    for para in paragraphs:
        if any(kw.lower() in para.lower() for kw in keywords):
            relevant.append(para)

    return '\n\n'.join(relevant)[:max_chars]
```

## Fallback Strategies

### FileRecommender Fallbacks

1. **MemAgent search** (primary)
2. **Keyword filename search** (if MemAgent returns 0)
3. **Safety net: all PDFs** (last resort)

```python
# Fallback 1: Keyword in filename
for filename in os.listdir(dir_path):
    if any(kw.lower() in filename.lower() for kw in keywords):
        fallback_files.append(...)

# Fallback 2: All PDFs
pdf_files = glob.glob('data/**/*.pdf', recursive=True)
```

---

# 10. Frontend Applications

## Streamlit Application (Production)

### Location
`apps/tax_assistant.py`

### Running
```bash
streamlit run apps/tax_assistant.py
```

### Architecture

The Streamlit app uses session state to track workflow progress:

```python
# Key session state variables
st.session_state.session_id           # Unique session ID
st.session_state.workflow_stage       # Current step
st.session_state.request_text         # User's question
st.session_state.suggested_categories # Step 1 output
st.session_state.confirmed_categories # User-confirmed
st.session_state.past_responses       # Step 2 output
st.session_state.recommended_files    # Step 4 output
st.session_state.selected_files       # User-selected docs
st.session_state.compiled_response    # Step 6 output
```

### Workflow Stages

| Stage | Description |
|-------|-------------|
| `step_1_request` | Initial request input |
| `step_1_review` | Category confirmation |
| `step_2_search` | Past response search |
| `step_2_review` | Past response selection |
| `step_4_recommend` | Tax database search |
| `step_4_review` | Document selection |
| `step_5_compile` | Response synthesis |
| `draft_review` | Human review |
| `complete` | Final display |

### UI Components

1. **Sidebar**
   - Session info
   - Reset button
   - Log viewer (optional)

2. **Main Area**
   - Step-by-step workflow
   - Content expanders for previews
   - Navigation buttons

### Styling

Custom CSS for:
- Step headers
- User boundary indicators (yellow background)
- Category pills
- Error/success boxes

## Reflex Application (Work in Progress)

### Location
`apps/reflex_app/`

### Structure
```
reflex_app/
├── rxconfig.py           # Reflex configuration
└── reflex_app/
    ├── __init__.py
    ├── reflex_app.py     # Main app entry
    ├── state.py          # State management
    └── components/
        ├── header.py     # Header component
        ├── progress.py   # Progress indicator
        ├── step_1.py     # Step 1 UI
        ├── step_2.py     # Step 2 UI
        ├── step_3.py     # Step 3 UI
        ├── step_4.py     # Step 4 UI
        ├── step_5.py     # Step 5 UI
        ├── step_6.py     # Step 6 UI
        └── ui.py         # Shared UI utilities
```

### Running
```bash
cd apps/reflex_app
reflex run
```

### State Management

```python
class TaxWorkflowState(rx.State):
    session_id: str
    current_step: int
    request_text: str
    categories: List[str]
    # ... etc
```

---

# 11. Key Design Patterns

## 1. Constraint Boundary Pattern

**Purpose:** Prevent hallucinations by restricting agent scope.

**Implementation:**
- Each agent receives explicit boundaries
- Boundaries come from user confirmations
- Agents validate boundaries before operations

```python
# Example: TaxResponseSearcher
if not categories:
    return AgentResult(
        success=False,
        error="Categories parameter is required"
    )
# Search proceeds ONLY within confirmed categories
```

## 2. Human-in-the-Loop Pattern

**Purpose:** User approval gates ensure quality and trust.

**Gates:**
1. Category confirmation (Step 1 → 2)
2. Document selection (Step 5 → 6)
3. Draft approval (Step 6 → Save)

## 3. Single Source of Truth Pattern

**Purpose:** Prevent state inconsistencies.

**Implementation:**
- `TaxPlanningSession` holds all workflow state
- Serialized after each step for recovery
- No agent maintains independent state

## 4. Single Save Point Pattern

**Purpose:** Prevent truncation and duplicate saves.

**Implementation:**
- Only `save_approved_response()` persists final responses
- Called only after user approval
- Includes all constraint metadata

## 5. Hybrid Search Pattern

**Purpose:** Combine LLM intelligence with deterministic reliability.

**Implementation:**
- Deterministic file I/O for completeness
- LLM for semantic understanding
- Fallbacks for reliability

## 6. Fresh Agent Pattern

**Purpose:** Prevent context pollution between operations.

**Implementation:**
```python
# Create fresh agent for each search operation
fresh_agent = Agent(memory_path=str(self.memory_path), max_tool_turns=1)
agent_response = fresh_agent.chat(query)
```

## 7. BaseAgent Pattern

**Purpose:** Consistent behavior across all specialized agents.

**Implementation:**
- All agents inherit from `BaseAgent`
- Standard error handling
- Consistent result wrapping
- Audit logging

---

# 12. Configuration & Settings

## Agent Settings

**Location:** `src/pjj_tax_legal/agent/settings.py`

```python
# Google Gemini AI configuration
GEMINI_MODEL = "gemini-pro-latest"

# Agent settings
MAX_TOOL_TURNS = 20        # Maximum iterations of tool loop

# Memory limits
MEMORY_PATH = "memory_dir"
FILE_SIZE_LIMIT = 1024 * 1024        # 1MB
DIR_SIZE_LIMIT = 1024 * 1024 * 10    # 10MB
MEMORY_SIZE_LIMIT = 1024 * 1024 * 100  # 100MB

# Engine
SANDBOX_TIMEOUT = 20  # seconds

# Paths
SYSTEM_PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"
SAVE_CONVERSATION_PATH = Path("output") / "conversations"
```

## Search Settings

**TaxResponseSearcher:**
```python
MAX_RESULTS = 15  # Maximum past responses to return
```

**FileRecommender:**
```python
MAX_NEW_RESULTS = 20  # Maximum documents to return
max_dirs = 30         # Maximum directories to search per query
```

## Environment Variables

The system uses Google Cloud Application Default Credentials. No API keys needed when properly authenticated.

For custom configuration, you can use `.env` file:
```bash
# .env
GOOGLE_CLOUD_PROJECT=gen-lang-client-0209516002
GOOGLE_CLOUD_LOCATION=us-central1
```

---

# 13. Error Handling & Logging

## Logging Configuration

**Location:** `src/pjj_tax_legal/agent/logging_config.py`

### Setting Up Logging

```python
from pjj_tax_legal.agent.logging_config import setup_logging, get_logger

# Initialize logging system
setup_logging()

# Get a logger for your module
logger = get_logger(__name__)

# Use the logger
logger.info("Operation started")
logger.debug("Debug details...")
logger.error("Error occurred", exc_info=True)
```

### Log Levels

| Level | Use For |
|-------|---------|
| DEBUG | Detailed diagnostic info |
| INFO | General operational messages |
| WARNING | Unexpected but handled situations |
| ERROR | Serious problems |

## Error Handling Pattern

All agents use consistent error handling via `BaseAgent`:

```python
def generate(self, ...):
    try:
        # ... operation ...
        return AgentResult(success=True, output=result, ...)
    except ValueError as e:
        return AgentResult(
            success=False,
            error=str(e),
            metadata={"error_type": "validation"}
        )
    except Exception as e:
        return self._handle_error("operation_name", e)
```

The `_handle_error` method:
1. Captures full traceback
2. Logs to console
3. Writes to coordination log
4. Returns standardized `AgentResult`

## Common Error Scenarios

### 1. Empty Categories
```python
if not categories:
    return AgentResult(
        success=False,
        error="Categories parameter is required"
    )
```

### 2. No Documents Found
```python
if not documents:
    return AgentResult(
        success=True,  # Not an error, just no results
        output=[],
        metadata={"total_found": 0}
    )
```

### 3. Gemini API Failure
```python
try:
    response = get_model_response(...)
except Exception as e:
    logger.error(f"Gemini API error: {e}")
    # Fall back to deterministic approach
```

---

# 14. Common Operations & Workflows

## Adding a New Tax Category

1. Create directory in `data/tax_legal/past_responses/`:
   ```
   19_New_Category/
   ```

2. Create directory in `data/tax_legal/tax_database/`:
   ```
   19_New_Category/
   ```

3. Update `CATEGORY_DIR_MAP` in both:
   - `src/pjj_tax_legal/orchestrator/tax_workflow/searcher.py`
   - `src/pjj_tax_legal/orchestrator/tax_workflow/recommender.py`

4. Update `DOMAIN_KEYWORDS` in:
   - `src/pjj_tax_legal/orchestrator/tax_workflow/planner.py`

## Adding a New Specialized Agent

1. Create new file in `src/pjj_tax_legal/orchestrator/tax_workflow/`

2. Inherit from `BaseAgent`:
   ```python
   from pjj_tax_legal.orchestrator.base import BaseAgent, AgentResult

   class NewAgent(BaseAgent):
       def __init__(self, agent: Agent, memory_path: Path):
           super().__init__(agent, memory_path)

       def generate(self, **kwargs) -> AgentResult:
           # Implementation
   ```

3. Register in TaxOrchestrator `__init__`:
   ```python
   self.new_agent = NewAgent(agent, memory_path)
   ```

## Changing the LLM Model

1. Update in `src/pjj_tax_legal/agent/settings.py`:
   ```python
   GEMINI_MODEL = "gemini-1.5-pro"  # or another model
   ```

## Adding New Memory Tools

1. Add function to `src/pjj_tax_legal/agent/tools.py`:
   ```python
   def new_tool(param: str) -> str:
       """Description for LLM."""
       # Implementation
       return result
   ```

2. The function is automatically available to LLM-generated code.

---

# 15. Troubleshooting Guide

## Common Issues

### 1. Import Errors

**Symptom:**
```
ModuleNotFoundError: No module named 'pjj_tax_legal'
```

**Solution:**
```bash
pip install -e .
```

### 2. Google Cloud Authentication

**Symptom:**
```
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**Solution:**
```bash
gcloud auth application-default login
```

### 3. Data Directory Not Found

**Symptom:**
```
Data directory not found: .../data/tax_legal
```

**Solution:**
Ensure `data/tax_legal/` exists with subdirectories:
- `past_responses/`
- `tax_database/`

### 4. Empty Search Results

**Symptom:**
Search returns 0 documents despite having files.

**Checks:**
1. Are files in the correct category subdirectories?
2. Do files have `.md` extension?
3. Are confirmed categories matching directory names?

**Debug:**
```python
# Check category mapping
from pjj_tax_legal.orchestrator.tax_workflow.searcher import TaxResponseSearcher
print(TaxResponseSearcher.CATEGORY_DIR_MAP)
```

### 5. Gemini API Timeout

**Symptom:**
Request takes too long or times out.

**Solution:**
The system uses streaming by default. If issues persist:
1. Check network connectivity to GCP
2. Check Vertex AI quotas
3. Consider reducing `max_tool_turns`

### 6. Sandbox Execution Timeout

**Symptom:**
```
Execution timeout exceeded
```

**Solution:**
Increase `SANDBOX_TIMEOUT` in settings.py (default: 20 seconds)

### 7. Session Not Recovering

**Symptom:**
Streamlit reset loses session data.

**Check:**
1. Is `users/` directory writable?
2. Is session ID consistent?

**Debug:**
```bash
ls data/tax_legal/users/user/sessions/
cat data/tax_legal/users/user/sessions/{session_id}.json
```

## Debug Logging

Enable verbose logging:

```python
import logging
logging.getLogger("pjj_tax_legal").setLevel(logging.DEBUG)
```

View logs in Streamlit:
1. Check sidebar "Show Logs" checkbox
2. Check terminal output

---

# 16. Appendix: File Reference

## Core Files Summary

| File | Purpose |
|------|---------|
| `src/pjj_tax_legal/agent/agent.py` | Main Agent class with chat loop |
| `src/pjj_tax_legal/agent/model.py` | Gemini API client |
| `src/pjj_tax_legal/agent/engine.py` | Sandboxed code execution |
| `src/pjj_tax_legal/agent/tools.py` | Memory tools for LLM |
| `src/pjj_tax_legal/agent/schemas.py` | Pydantic data models |
| `src/pjj_tax_legal/agent/settings.py` | Configuration constants |
| `src/pjj_tax_legal/orchestrator/base/base_agent.py` | Base class for agents |
| `src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py` | Master coordinator |
| `src/pjj_tax_legal/orchestrator/tax_workflow/planner.py` | Request categorizer |
| `src/pjj_tax_legal/orchestrator/tax_workflow/searcher.py` | Past response search |
| `src/pjj_tax_legal/orchestrator/tax_workflow/recommender.py` | Tax database search |
| `src/pjj_tax_legal/orchestrator/tax_workflow/compiler.py` | Response synthesis |
| `src/pjj_tax_legal/orchestrator/tax_workflow/tracker.py` | Citation embedding |
| `apps/tax_assistant.py` | Streamlit frontend |
| `apps/reflex_app/reflex_app/state.py` | Reflex state management |

## Package Structure

```
pjj-tax-legal/
├── apps/
│   ├── tax_assistant.py       # Streamlit app
│   └── reflex_app/            # Reflex app (WIP)
├── data/
│   └── tax_legal/             # Data directory
├── src/
│   └── pjj_tax_legal/
│       ├── __init__.py
│       ├── agent/             # Agent layer
│       └── orchestrator/      # Orchestrator layer
├── pyproject.toml             # Package configuration
├── CLAUDE.md                  # Instructions for Claude
└── SYSTEM_DOCUMENTATION.md    # This file
```

---

# End of Documentation

**For questions or issues:**
- Check the troubleshooting guide above
- Review relevant source files
- Check existing logs

**Quick Start Checklist:**
1. [ ] Python 3.10+ installed
2. [ ] `pip install -e .` completed
3. [ ] Google Cloud authenticated
4. [ ] Data directory exists with content
5. [ ] `streamlit run apps/tax_assistant.py` works
