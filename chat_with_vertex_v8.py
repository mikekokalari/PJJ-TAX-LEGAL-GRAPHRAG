
import os
from google.cloud import discoveryengine_v1 as discoveryengine

# --- Configuration ---
# 4. CRITICAL FIX: Use the REAL Engine ID found in the URL.
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "global"
COLLECTION_ID = "default_collection"
ENGINE_ID = "vca-tax-legal-app_1767506209552"  # <--- THIS IS THE FIX
SERVING_CONFIG_ID = "default_search"

# 1. & 3. Initialize the Search Service Client
try:
    search_client = discoveryengine.SearchServiceClient()
except Exception as e:
    print(f"Error initializing client. Have you authenticated? Error: {e}")
    exit()

# Manually construct the serving config path with the correct Engine ID
SERVING_CONFIG = (
    f"projects/{PROJECT_ID}/locations/{LOCATION}/collections/{COLLECTION_ID}/"
    f"engines/{ENGINE_ID}/servingConfigs/{SERVING_CONFIG_ID}"
)

def ask_question(query_text: str):
    """
    Sends a search request to the correctly identified Vertex AI Search ENGINE.
    
    Args:
        query_text: The user's question.
    """
    # Build SearchRequest
    content_search_spec = discoveryengine.SearchRequest.ContentSearchSpec(
        snippet_spec=discoveryengine.SearchRequest.ContentSearchSpec.SnippetSpec(
            return_snippet=True
        ),
        extractive_content_spec=discoveryengine.SearchRequest.ContentSearchSpec.ExtractiveContentSpec(
            max_extractive_answer_count=1,
            max_extractive_segment_count=1,
        )
    )

    query_expansion_spec = discoveryengine.SearchRequest.QueryExpansionSpec(
        condition=discoveryengine.SearchRequest.QueryExpansionSpec.Condition.AUTO
    )

    request = discoveryengine.SearchRequest(
        serving_config=SERVING_CONFIG,
        query=query_text,
        content_search_spec=content_search_spec,
        query_expansion_spec=query_expansion_spec,
    )

    try:
        response = search_client.search(request)
        
        # PRINTING
        print("\n--- AI Extractive Answer ---")
        if not response.results:
            print("  - No results found for this query.")
            return

        for result in response.results:
            data = result.document.derived_struct_data
            
            # Logic to find and print text
            extractive_segments = data.get('extractive_segments')
            if extractive_segments and extractive_segments[0].get('content'):
                print(f"Segment: {extractive_segments[0]['content']}")
            else:
                snippets = data.get('snippets')
                if snippets and snippets[0].get('snippet'):
                    print(f"Snippet: {snippets[0]['snippet']}")
                else:
                    print("No extractive segment or snippet found for this result.")
            print("--------------------------")

    except Exception as e:
        print(f"\nAn error occurred while searching: {e}")

# 5. Loop while True
if __name__ == "__main__":
    print("--- Vertex AI Search Chat v8 (Correct Engine ID) ---")
    print(f"Engine: {ENGINE_ID}")
    print("--------------------------------------------------")
    
    while True:
        query = input("\nAsk a Tax Law question (or 'exit'): ")
        if query.lower() == 'exit':
            print("Exiting chat.")
            break
        if not query:
            continue
            
        ask_question(query)
