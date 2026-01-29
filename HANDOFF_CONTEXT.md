# 🚨 CRITICAL ISSUE: Vertex AI 404 (Region/Routing)

## Current Status
* **Project:** `gen-lang-client-0209516002` (Paid/Billing Enabled).
* **User Location:** Vietnam.
* **Authentication:** **SUCCESS**. User has authenticated via `gcloud auth application-default login`. Logs confirm credentials are saved and recognized.
* **The Error:** `404 Publisher Model ... not found`.
    * We are requesting `gemini-1.5-pro-001` (and others) in location `us-central1`.
    * Google Cloud is returning a 404, which implies the model is not reachable from this location/project combo.

## The Hypothesis
The project is likely region-locked or experiencing routing issues between Vietnam and the default `us-central1` data center. We have tried forcing `us-central1` without success.

## REQUIRED NEXT ACTION (For New Agent)
**Do not ask for screenshots. The error is confirmed.**

You must immediately rewrite `src/pjj_tax_legal/utils/llm_provider.py` to implement a **"Region Hopper"**:
1.  **Primary Target:** `asia-southeast1` (Singapore) - This is the standard region for Vietnam.
2.  **Secondary Target:** `us-central1` (Iowa) - As a fallback.
3.  **Model Iteration:** Try `gemini-1.5-pro-001`, then `gemini-1.5-flash-001`.
4.  **Live Test:** The code MUST attempt a `generate_content("test")` during initialization. If it hits a 404, it must catch the error and try the next Region/Model combination immediately.

**Goal:** A self-healing `llm_provider.py` that finds the working data center automatically.
