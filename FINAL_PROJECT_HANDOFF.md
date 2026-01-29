# VCA Tax & Legal RAG - Project Handoff Log
**Date:** January 4, 2026
**Status:** SUCCESS (Enterprise Engine Active)

## 1. The Critical Configuration (Start Here)
If you are restarting this project, **DO NOT** create a new App. Use these exact IDs:
* **Google Cloud Project:** `gen-lang-client-0209516002`
* **Data Store ID:** `vca-tax-legal-datastore` (Contains ~2,400 .txt files)
* **App / Engine ID:** `vca-tax-legal-app_1767506209552` (Enterprise Search Enabled)
* **Region:** `global`
* **Collection:** `default_collection`

## 2. The Architecture Fixes (What We Learned)
We encountered 3 major roadblocks that are now solved:

### A. The 'Markdown' Trap
* **Issue:** Vertex AI Search (Unstructured) rejected `*.md` files with a silent 'content.mime_type' error.
* **Fix:** We renamed all local files to `*.txt` before uploading. **Do not use .md files for this Data Store.**

### B. The 'App' Requirement
* **Issue:** Connecting directly to the Data Store allowed 'Search' but blocked 'Enterprise Features' (Summarization/Extraction).
* **Fix:** We created a 'Custom Search App' wrapper. Scripts must target the **Engine ID** (`vca-tax-legal-app_...`), NOT the Data Store ID.

### C. The 'Network' Glitch (WinError 10054)
* **Issue:** Scripts failed with 'tcp handshaker shutdown' (503) on Windows.
* **Fix:** We force the Python client to use REST instead of gRPC.
    * *Code:* `client = discoveryengine.SearchServiceClient(transport='rest')`

## 3. The Working Python Script Template
Use this code block to connect immediately in the new session:

```python
from google.cloud import discoveryengine_v1 as discoveryengine

# CONFIGURATION
PROJECT_ID = 'gen-lang-client-0209516002'
LOCATION = 'global'
COLLECTION = 'default_collection'
ENGINE_ID = 'vca-tax-legal-app_1767506209552' # <--- CRITICAL ID
SERVING_CONFIG = f'projects/{PROJECT_ID}/locations/{LOCATION}/collections/{COLLECTION}/engines/{ENGINE_ID}/servingConfigs/default_search'

def ask_vertex(query):
    # Use REST to avoid Windows firewall/SSL issues
    client = discoveryengine.SearchServiceClient(transport='rest')
    
    req = discoveryengine.SearchRequest(
        serving_config=SERVING_CONFIG,
        query=query,
        # Enable Enterprise Extraction
        content_search_spec={
            'snippet_spec': {'return_snippet': True},
            'extractive_content_spec': {'max_extractive_answer_count': 1}
        },
        query_expansion_spec={'condition': 'AUTO'}
    )
    return client.search(req)
```

## 4. Pending Tasks for Next Session
1.  **Stress Test:** Ask about 'Foreign Contractor Tax' (FCT) to verify extraction depth.
2.  **Frontend:** Connect this Python logic to the user's web interface.
3.  **Spanner Migration:** (Long term) User mentioned moving data to Google Spanner.
