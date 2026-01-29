from google.cloud import discoveryengine_v1 as discoveryengine

PROJECT_ID = 'gen-lang-client-0209516002'
LOCATION = 'global'
COLLECTION = 'default_collection'
ENGINE_ID = 'vca-tax-legal-app_1767506209552'
SERVING_CONFIG = f'projects/{PROJECT_ID}/locations/{LOCATION}/collections/{COLLECTION}/engines/{ENGINE_ID}/servingConfigs/default_search'

def ask_vertex(query):
    client = discoveryengine.SearchServiceClient(transport='rest')
    
    # Updated to retrieve more context
    req = discoveryengine.SearchRequest(
        serving_config=SERVING_CONFIG,
        query=query,
        page_size=10, # Return up to 10 documents
        content_search_spec={
            'snippet_spec': {'return_snippet': True},
            'extractive_content_spec': {'max_extractive_answer_count': 5} # Increase from 1 to 5 to capture more relevant sections
        },
        query_expansion_spec={'condition': 'AUTO'}
    )
    return client.search(req)