# Runtime Data Flow Documentation

This document traces the **runtime execution flow** from the user's perspective through the 6-step tax workflow. For each step, it documents the user action, backend trigger, source location, and data flow.

---

## System Entry Point

### Frontend Initialization

**Source Location:** `apps/tax_assistant.py:44-57`

When the Streamlit app starts:

```
User Action: Run `streamlit run apps/tax_assistant.py`

Backend Trigger:
  1. Agent initialization
  2. TaxOrchestrator initialization

Function Calls:
  Agent.__init__() → src/pjj_tax_legal/agent/agent.py:26-66
  TaxOrchestrator.__init__() → src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:118-156

Data Flow:
  Input:
    - memory_path = "data/tax_legal/" (Path to tax database and past responses)

  Initialization Chain:
    Agent(memory_path)
      → create_gemini_client() [model.py:20-41]
      → vertexai.init(project="gen-lang-client-0209516002", location="us-central1")
      → genai.GenerativeModel(model_name=GEMINI_MODEL)

    TaxOrchestrator(agent, memory_path)
      → Initializes 5 specialized agents:
         - RequestCategorizer(agent, memory_path)
         - TaxResponseSearcher(agent, memory_path)
         - FileRecommender(agent, memory_path)
         - TaxResponseCompiler(agent, memory_path)
         - CitationTracker(agent, memory_path)
```

---

## Step 1: Request Categorization

### User Action
User types a tax question in the text area and clicks **"Submit Request & Analyze"** button.

**UI Location:** `apps/tax_assistant.py:203-241`

### Backend Trigger

```
Frontend Call:
  orchestrator.run_workflow(
      request=request_input,
      session_id=st.session_state.session_id,
      user_id='user',
      step=1
  )

Source Location: src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:158-268
```

### Execution Flow

```
TaxOrchestrator.run_workflow(step=1)
  │
  ├─→ _load_or_create_session() [orchestrator.py:515-538]
  │     Creates TaxPlanningSession with session_id, user_id, request
  │
  └─→ _execute_step_1_categorize(session) [orchestrator.py:271-303]
        │
        └─→ RequestCategorizer.generate(request=session.original_request)
              Source: src/pjj_tax_legal/orchestrator/tax_workflow/planner.py:82-206
```

### RequestCategorizer Internal Flow

```
RequestCategorizer.generate(request)
  │
  ├─→ Input Validation [planner.py:100-113]
  │     Checks: len(request) >= 10 characters
  │
  ├─→ _keyword_classification(request_lower) [planner.py:208-231]
  │     - Matches against DOMAIN_KEYWORDS dict
  │     - Returns Dict[domain, score] where score = matches/5, capped at 1.0
  │
  ├─→ _gemini_classification(request) [planner.py:233-285]
  │     │
  │     └─→ Agent.generate_response(prompt) [agent.py:156-185]
  │           │
  │           └─→ Agent.chat(prompt) [agent.py:92-154]
  │                 │
  │                 └─→ get_model_response(messages, client) [model.py:67-152]
  │                       │
  │                       └─→ Gemini API Call (streaming)
  │                             client.start_chat(history)
  │                             chat_session.send_message(prompt, stream=True)
  │
  ├─→ _extract_domains_from_response(gemini_response) [planner.py:287-322]
  │     Parses natural language response, counts domain mentions
  │     Returns: {domain: 0.9 if 2+ mentions, 0.7 if 1 mention, 0.0 if none}
  │
  ├─→ _combine_scores(keyword_scores, gemini_scores) [planner.py:324-353]
  │     Weighted average: 60% keyword + 40% Gemini
  │
  └─→ Filter categories with score > 0.3 [planner.py:135-150]
        Returns top categories sorted by confidence
```

### Data Flow

```
Input:
  request: str  # User's tax question

Output (AgentResult):
  success: bool
  output: {
    "suggested_categories": ["CIT", "Transfer Pricing", ...],
    "confidence": 0.85,
    "confidence_by_category": {"CIT": 0.9, "Transfer Pricing": 0.7}
  }
  metadata: {
    "classification_method": "keyword + Gemini (weighted)",
    "keyword_matches": {...},
    "gemini_scores": {...},
    "combined_scores": {...}
  }
```

---

## Step 1 → Step 2 Transition: User Confirms Categories

### User Action
User reviews suggested categories, optionally modifies selection, and clicks **"Confirm Categories"**.

**UI Location:** `apps/tax_assistant.py:247-280`

### Data Flow
```
st.session_state.confirmed_categories = user_selected_categories
st.session_state.workflow_stage = "step_2_search"
```

---

## Step 2: Search Past Responses

### User Action
Automatic - triggered when workflow_stage changes to "step_2_search".

**UI Location:** `apps/tax_assistant.py:286-311`

### Backend Trigger

```
Frontend Call:
  orchestrator.run_workflow(
      request=st.session_state.request_text,
      session_id=st.session_state.session_id,
      user_id='user',
      step=2,
      confirmed_categories=st.session_state.confirmed_categories  # USER BOUNDARY
  )

Source Location: src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:305-343
```

### Execution Flow

```
TaxOrchestrator._execute_step_2_search_past(session)
  │
  └─→ TaxResponseSearcher.generate(
        request=session.original_request,
        categories=session.confirmed_categories  # CONSTRAINT BOUNDARY
      )
      Source: src/pjj_tax_legal/orchestrator/tax_workflow/searcher.py:310-500
```

### TaxResponseSearcher Internal Flow (HYBRID Architecture)

```
TaxResponseSearcher.generate(request, categories)
  │
  ├─→ CONSTRAINT CHECK [searcher.py:341-354]
  │     if not categories: return error (no autonomous search allowed)
  │
  ├─→ Map categories to directory names [searcher.py:360-365]
  │     "CIT" → "past_responses/01_CIT"
  │     Uses CATEGORY_DIR_MAP [searcher.py:56-75]
  │
  ├─→ HYBRID STEP 1: Deterministic File Reading [searcher.py:370-388]
  │     _read_all_files_in_directories(absolute_category_dirs) [searcher.py:268-304]
  │       - Walks each directory
  │       - Reads all .md files
  │       - Skips YAML frontmatter
  │       - Returns List[{filename, directory, full_path, content}]
  │
  ├─→ HYBRID STEP 2: Semantic Keyword Extraction [searcher.py:393-400]
  │     _get_semantic_keywords_with_gemini(request) [searcher.py:127-150]
  │       │
  │       └─→ Agent.generate_text(prompt) [agent.py:187-220]
  │             Direct LLM call WITHOUT tool loop
  │             │
  │             └─→ get_model_response(temp_messages, client) [model.py:67-152]
  │
  │     FALLBACK: _extract_keywords(request) [searcher.py:152-216]
  │       Deterministic keyword extraction if Gemini fails
  │
  ├─→ HYBRID STEP 3: Filter Files by Keywords [searcher.py:405-426]
  │     Match keywords against file content (case-insensitive)
  │     Fallback: match against filenames
  │     Final fallback: use all files sorted by content length
  │
  └─→ HYBRID STEP 4: Extract Relevant Paragraphs [searcher.py:431-451]
        _extract_relevant_paragraphs(content, keywords, max_chars=3000)
        Returns paragraphs containing keywords
```

### Data Flow

```
Input:
  request: str                    # Original tax question
  categories: List[str]           # User-confirmed categories (CONSTRAINT)

Output (AgentResult):
  success: bool
  output: [                       # List of past responses
    {
      "filename": "case_2023_vat_export.md",
      "full_path": "/data/tax_legal/past_responses/02_VAT/...",
      "content": "...(up to 3000 chars)...",
      "summary": "...(first 250 chars)...",
      "categories": ["VAT"],
      "files_used": ["case_2023_vat_export.md"],
      "date_created": "Unknown"
    },
    ...
  ]
  metadata: {
    "total_found": 5,
    "search_time_ms": 1234,
    "search_scope": "past_responses",
    "search_method": "HYBRID (deterministic file I/O + keyword extraction)",
    "categories_searched": ["CIT", "VAT"],
    "keywords_used": ["export", "vat", "0%", ...],
    "files_scanned": 50,
    "files_matched": 12
  }
```

---

## Step 3: User Selects Past Responses

### User Action
User reviews past response previews in expandable sections, selects relevant ones via multiselect, and clicks **"Continue to Document Search"**.

**UI Location:** `apps/tax_assistant.py:317-370`

### Data Flow
```
st.session_state.selected_past_responses = [selected_response_dicts]
st.session_state.workflow_stage = "step_4_recommend"
```

---

## Step 4: Search Tax Database

### User Action
Automatic - triggered when workflow_stage changes to "step_4_recommend".

**UI Location:** `apps/tax_assistant.py:376-401`

### Backend Trigger

```
Frontend Call:
  orchestrator.run_workflow(
      request=st.session_state.request_text,
      session_id=st.session_state.session_id,
      user_id='user',
      step=4,
      confirmed_categories=st.session_state.confirmed_categories  # CONSTRAINT
  )

Source Location: src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:345-391
```

### Execution Flow

```
TaxOrchestrator._execute_step_4_search_documents(session)
  │
  └─→ FileRecommender.generate(
        request=session.original_request,
        categories=session.confirmed_categories,    # CONSTRAINT BOUNDARY
        suggested_files=session.past_responses_suggested_files
      )
      Source: src/pjj_tax_legal/orchestrator/tax_workflow/recommender.py:301-564
```

### FileRecommender Internal Flow (MemAgent Architecture)

```
FileRecommender.generate(request, categories, suggested_files)
  │
  ├─→ CONSTRAINT CHECK [recommender.py:336-348]
  │     if not categories: return error (no autonomous search allowed)
  │
  ├─→ Map categories to directory names [recommender.py:354-359]
  │     "CIT" → "tax_database/01_CIT"
  │     Uses CATEGORY_DIR_MAP [recommender.py:56-75]
  │
  ├─→ MEMAGENT STEP 1: Pre-flatten Directories [recommender.py:364-389]
  │     _get_all_subdirectories(category_dirs) [recommender.py:102-137]
  │       tax_database has nested structure:
  │         02_VAT/CV 2018/file.md
  │         02_VAT/CV 2019/file.md
  │       Returns all leaf directories containing .md files
  │
  ├─→ MEMAGENT STEP 2: Create Fresh Agent [recommender.py:393-395]
  │     fresh_agent = Agent(memory_path=str(self.memory_path), max_tool_turns=1)
  │
  ├─→ MEMAGENT STEP 3: Build MemAgent Prompt [recommender.py:400-451]
  │     Prompt instructs Agent to write Python code using:
  │       - os.chdir(directory)
  │       - list_files()        # No arguments
  │       - read_file(filename)
  │       - results.append({...})
  │
  ├─→ MEMAGENT STEP 4: Execute Agent Search [recommender.py:458-467]
  │     agent_response = fresh_agent.chat(constrained_query)
  │       │
  │       └─→ Agent.chat(message) [agent.py:92-154]
  │             │
  │             ├─→ get_model_response() [model.py:67-152]
  │             │     Gemini generates Python code
  │             │
  │             ├─→ extract_python_code(response) [utils.py]
  │             │
  │             └─→ execute_sandboxed_code(code, allowed_path, import_module) [engine.py]
  │                   Executes Python in sandbox with:
  │                     - os.chdir() restricted to allowed_path
  │                     - list_files() from pjj_tax_legal.agent.tools
  │                     - read_file() from pjj_tax_legal.agent.tools
  │                   Returns: (execution_results_dict, stdout_str)
  │
  ├─→ MEMAGENT STEP 5: Extract Results [recommender.py:472-516]
  │     _extract_results_from_response(agent_response, categories)
  │       Looks for 'results' variable in execution_results
  │       Falls back to parsing reply text for .md file mentions
  │
  └─→ FALLBACK SEARCHES [recommender.py:476-516]
        If MemAgent returns 0 results:
          1. Keyword fallback: match keywords against filenames
          2. Safety net: find all PDFs in data/ directory
```

### Data Flow

```
Input:
  request: str                    # Original tax question
  categories: List[str]           # User-confirmed categories (CONSTRAINT)
  suggested_files: List[str]      # Files from selected past responses (optional)

Output (AgentResult):
  success: bool
  output: [                       # List of tax documents
    {
      "filename": "CV_2018_VAT_export_software.md",
      "category": "VAT",
      "subcategory": "General",
      "size": "Unknown",
      "date_issued": "Unknown",
      "content": "...(up to 3000 chars)...",
      "summary": "...(first 250 chars)..."
    },
    ...
  ]
  metadata: {
    "total_found": 15,
    "search_time_ms": 2345,
    "search_scope": "tax_database",
    "search_method": "MemAgent (os.chdir + list_files + read_file)",
    "categories_searched": ["CIT", "VAT"],
    "directories_searched": 30
  }
```

---

## Step 5: User Selects Documents

### User Action
User reviews document previews in expandable sections, selects relevant ones via multiselect, and clicks **"Synthesize Response"**.

**UI Location:** `apps/tax_assistant.py:407-462`

### Data Flow
```
st.session_state.selected_files = [selected_document_dicts]
st.session_state.workflow_stage = "step_5_compile"

# Build file contents dict for synthesis
file_contents = {
    doc["filename"]: doc["content"]  # Full 3000-char content
    for doc in st.session_state.selected_files
}
```

---

## Step 6: Response Synthesis (6a + 6b)

### User Action
Automatic - triggered when workflow_stage changes to "step_5_compile".

**UI Location:** `apps/tax_assistant.py:468-498`

### Backend Trigger

```
Frontend Call:
  orchestrator.run_workflow(
      request=st.session_state.request_text,
      session_id=st.session_state.session_id,
      user_id='user',
      step=6,
      confirmed_categories=st.session_state.confirmed_categories,
      selected_documents=[d["filename"] for d in selected_files],  # USER BOUNDARY
      selected_file_contents=file_contents                          # USER BOUNDARY
  )

Source Location: src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:393-463
```

### Execution Flow

```
TaxOrchestrator._execute_step_6_synthesis_verification_citation(session)
  │
  ├─→ STEP 6a: TaxResponseCompiler.generate(...) [orchestrator.py:405-422]
  │     │
  │     └─→ Synthesize KPMG-format memorandum
  │         Source: src/pjj_tax_legal/orchestrator/tax_workflow/compiler.py:107-216
  │
  └─→ STEP 6b: CitationTracker.generate(...) [orchestrator.py:431-438]
        │
        └─→ Embed citations in response
            Source: src/pjj_tax_legal/orchestrator/tax_workflow/tracker.py:45-128
```

### TaxResponseCompiler Internal Flow

```
TaxResponseCompiler.generate(request, selected_files, selected_file_contents, categories)
  │
  ├─→ Input Validation [compiler.py:132-142]
  │     Checks: request not empty, files selected, contents provided
  │
  ├─→ _build_context(selected_files, selected_file_contents) [compiler.py:218-229]
  │     Concatenates all file contents with separators:
  │       "[filename1]\n{content1}\n\n---\n\n[filename2]\n{content2}..."
  │
  ├─→ _build_prompt(request, context, categories) [compiler.py:231-260]
  │     Creates prompt with:
  │       - CRITICAL CONSTRAINT BOUNDARIES (source-only, no hallucination)
  │       - Client request
  │       - Tax categories
  │       - Source documents (ONLY SOURCE OF TRUTH)
  │       - KPMG memo format instructions
  │
  └─→ Agent.generate_text(prompt) [compiler.py:167]
        Source: src/pjj_tax_legal/agent/agent.py:187-220
        │
        └─→ Direct LLM call WITHOUT tool loop (no MemAgent interference)
              │
              └─→ get_model_response(temp_messages, client) [model.py:67-152]
                    │
                    └─→ Gemini API streaming call
                          client.start_chat(history=[])
                          chat_session.send_message(prompt, stream=True)
```

### CitationTracker Internal Flow

```
CitationTracker.generate(response, selected_file_contents)
  │
  ├─→ Input Validation [tracker.py:68-73]
  │     Checks: response not empty, source documents provided
  │
  ├─→ _embed_citations(response, sources) [tracker.py:130-176]
  │     │
  │     └─→ Agent.generate_response(prompt) [tracker.py:163]
  │           Asks Gemini to add [Source: filename] citations
  │           after each major claim
  │
  └─→ _extract_citations(response_with_citations, sources) [tracker.py:217-245]
        Regex pattern: r'\[Source: ([^\]]+)\]'
        Returns list of {source, citations_count, content_length}
```

### Data Flow

```
Input:
  request: str                              # Original tax question
  selected_files: List[str]                 # Filenames (USER BOUNDARY)
  selected_file_contents: Dict[str, str]    # {filename: content} (USER BOUNDARY)
  categories: List[str]                     # Confirmed categories

TaxResponseCompiler Output (AgentResult):
  success: bool
  output: str  # KPMG-format memorandum text (2-4 pages)
  metadata: {
    "model": "gemini-pro-latest",
    "prompt_tokens": 1500,
    "response_tokens": 2000,
    "processing_time_ms": 5000,
    "files_used": 5,
    "context_tokens": 3000,
    "source_only_constraint": True
  }

CitationTracker Output (AgentResult):
  success: bool
  output: {
    "response_text": "...memorandum with [Source: filename] citations...",
    "citations": [
      {"source": "CV_2018_VAT.md", "citations_count": 5, "content_length": 3000},
      {"source": "TT_219_2013.md", "citations_count": 3, "content_length": 2500}
    ],
    "citation_count": 2
  }
  metadata: {
    "total_citations": 2,
    "citation_method": "source_matching_with_embedding",
    "source_only_constraint": True
  }
```

---

## Step 6 Finalization: User Reviews and Approves

### User Action
User reviews draft response and source documents, then clicks **"Approve & Finalize"**.

**UI Location:** `apps/tax_assistant.py:504-549`

### Data Flow
```
st.session_state.cited_response = st.session_state.draft_response
st.session_state.workflow_stage = "complete"
```

---

## LLM Call Stack Summary

All LLM calls flow through the same path:

```
Agent Method                    → get_model_response()  → Gemini API
─────────────────────────────────────────────────────────────────────
Agent.chat(message)             → Full MemAgent loop with Python execution
  ├─ Used by: FileRecommender (MemAgent search)
  └─ Can execute sandboxed Python code

Agent.generate_response(prompt) → Wrapper around chat(), returns string
  ├─ Used by: RequestCategorizer (classification)
  └─ Used by: CitationTracker (citation embedding)

Agent.generate_text(prompt)     → Direct LLM call, NO tool loop
  ├─ Used by: TaxResponseSearcher (keyword extraction)
  └─ Used by: TaxResponseCompiler (memo synthesis)
```

---

## Gemini API Call Details

**Source Location:** `src/pjj_tax_legal/agent/model.py:67-152`

```
get_model_response(messages, message, system_prompt, client)
  │
  ├─→ Process messages into Gemini format [model.py:93-113]
  │     - Extract system instruction
  │     - Build history (all messages except last)
  │     - Last message = current prompt
  │
  ├─→ Create GenerativeModel with system instruction [model.py:116-125]
  │     client = genai.GenerativeModel(
  │       model_name=GEMINI_MODEL,  # from settings.py
  │       system_instruction=system_instruction_content
  │     )
  │
  └─→ Streaming API call [model.py:131-148]
        chat_session = client.start_chat(history=gemini_history)
        stream = chat_session.send_message(current_prompt_message_content, stream=True)

        for chunk in stream:
          parts.append(chunk.text)

        return "".join(parts)
```

---

## Session State Persistence

**Source Location:** `src/pjj_tax_legal/orchestrator/tax_workflow/orchestrator.py:540-569`

After each step, session state is saved to disk for recovery:

```
TaxOrchestrator._save_session(session)
  │
  └─→ Saves to: {runtime_path}/users/{user_id}/sessions/{session_id}.json
        Contains all TaxPlanningSession fields:
          - session_id, user_id, created_at
          - original_request
          - suggested_categories, confirmed_categories
          - past_responses_found, selected_past_response
          - documents_found, selected_documents
          - synthesized_response, response_with_citations
          - approval_status, current_step
```

---

## Quick Reference: "When I do X, the system runs Y in file Z"

| User Action | Function Called | File Location |
|-------------|-----------------|---------------|
| Click "Submit Request & Analyze" | `TaxOrchestrator.run_workflow(step=1)` → `RequestCategorizer.generate()` | `orchestrator.py:271-303` → `planner.py:82-206` |
| Click "Confirm Categories" | Streamlit state update only | `tax_assistant.py:268-275` |
| Auto: Search past responses | `TaxOrchestrator.run_workflow(step=2)` → `TaxResponseSearcher.generate()` | `orchestrator.py:305-343` → `searcher.py:310-500` |
| Click "Continue to Document Search" | Streamlit state update only | `tax_assistant.py:364-366` |
| Auto: Search tax database | `TaxOrchestrator.run_workflow(step=4)` → `FileRecommender.generate()` | `orchestrator.py:345-391` → `recommender.py:301-564` |
| Click "Synthesize Response" | `TaxOrchestrator.run_workflow(step=6)` → `TaxResponseCompiler.generate()` + `CitationTracker.generate()` | `orchestrator.py:393-463` → `compiler.py:107-216` + `tracker.py:45-128` |
| Click "Approve & Finalize" | Streamlit state update only | `tax_assistant.py:534-537` |
| (Admin) Save approved response | `TaxOrchestrator.save_approved_response()` | `orchestrator.py:465-513` |

---

## Constraint Boundaries Summary

| Step | Constraint Type | Enforcement Location |
|------|-----------------|---------------------|
| Step 1 | Input validation (min 10 chars) | `planner.py:100-113` |
| Step 2 | Categories required (no autonomous search) | `searcher.py:341-354` |
| Step 2 | Search scope: `past_responses/` only | `searcher.py:360-365` |
| Step 4 | Categories required (no autonomous search) | `recommender.py:336-348` |
| Step 4 | Search scope: `tax_database/` only | `recommender.py:354-359` |
| Step 6 | Source-only synthesis (no external knowledge) | `compiler.py:233-260` |
| Step 6 | Citations from selected documents only | `tracker.py:145-160` |
