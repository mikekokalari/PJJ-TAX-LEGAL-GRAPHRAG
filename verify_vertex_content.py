import sys
import logging
from src.pjj_tax_legal.utils.vertex_connection import ask_vertex

# Configure logging
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def verify_document(doc_name, query_term):
    print(f"\n--- Searching for {doc_name} ---")
    try:
        response = ask_vertex(query_term)
        
        found = False
        if hasattr(response, 'results'):
            print(f"Vertex returned {len(response.results)} results.")
            for result in response.results:
                data = result.document.derived_struct_data
                title = data.get('title', 'Untitled')
                link = data.get('link', 'No Link')
                snippets = data.get('snippets', [])
                
                print(f"Result: {title} ({link})")
                
                # Check if title matches or looks relevant
                if doc_name.lower() in title.lower() or query_term.lower() in title.lower():
                    found = True
                    print(f"*** FOUND MATCH: {title} ***")
                    
                    # specific check for software export conditions if found
                    combined_snippet = "\n".join([s.get('snippet', '') for s in snippets])
                    if "software" in combined_snippet.lower() or "phần mềm" in combined_snippet.lower():
                        print("Content mention 'software' found in snippets.")
                        print(f"Snippet: {combined_snippet[:500]}...")
        else:
            print("No results attribute in response.")
            
        if not found:
            print(f"WARNING: Specific document '{doc_name}' not identified in top results.")

    except Exception as e:
        print(f"Error searching for {doc_name}: {e}")

if __name__ == "__main__":
    # Test for Decree 181/2025/ND-CP
    verify_document("Decree 181/2025/ND-CP", "181/2025/ND-CP")
    
    # Test for Circular 69/2025/TT-BTC
    verify_document("Circular 69/2025/TT-BTC", "69/2025/TT-BTC")
    
    # Test for software export specific query
    print("\n--- Checking for 'Software Export' context ---")
    verify_document("Software Export Regs", "phần mềm xuất khẩu VAT 2025")
