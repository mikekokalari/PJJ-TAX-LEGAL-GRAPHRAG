import sys
import os

# Add 'src' to python path so we can find the modules
sys.path.insert(0, os.path.abspath('src'))

try:
    print("Attempting to import ask_vertex...")
    from pjj_tax_legal.utils.vertex_connection import ask_vertex
    print("Import successful. Sending query...")
    
    # Run the query
    results = ask_vertex('Foreign Contractor Tax')
    print("Query successful!")
    
    # Print a snippet of the first result to prove it works
    if results.results:
        first_doc = results.results[0].document
        title = first_doc.derived_struct_data.get('title', 'No Title')
        print(f"FOUND DOCUMENT: {title}")
    else:
        print("No results found, but connection was successful.")
        
except Exception as e:
    print(f"CRITICAL FAILURE: {e}")