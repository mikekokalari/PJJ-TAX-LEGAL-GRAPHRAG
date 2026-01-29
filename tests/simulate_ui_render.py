import sys
import os

# Add 'src' to python path
sys.path.insert(0, os.path.abspath('src'))

try:
    from pjj_tax_legal.utils.vertex_connection import ask_vertex
except ImportError as e:
    print(f"Failed to import ask_vertex: {e}")
    print("Please ensure 'src' is in the python path and the module is correctly structured.")
    sys.exit(1)

# Call the function
print("Calling ask_vertex('Foreign Contractor Tax')...")
response = ask_vertex("Foreign Contractor Tax")
print("Call successful.")

# Inspect the results
if not response or not response.results:
    print("No results found.")
    sys.exit(0)

first_result = response.results[0]
doc = first_result.document

print("\n--- INSPECTION RESULTS ---")
print(f"Type of first_result: {type(first_result)}")
print(f"Type of doc: {type(doc)}")
print(f"doc attributes: {dir(doc)}")
print(f"Type of doc.derived_struct_data: {type(doc.derived_struct_data)}")

print("\n--- DATA EXTRACTION LOGIC ---")

# a) Document Title
title_logic = "result.document.derived_struct_data.get('title', 'No Title Found')"
title = doc.derived_struct_data.get('title', 'No Title Found')
print(f"Title Extraction: {title_logic} -> '{title}'")

# b) Text Snippet
snippet_logic = "result.document.derived_struct_data.get('snippets', [{}])[0].get('snippet', 'No Snippet Found')"
snippet = "No Snippet Found"
if doc.derived_struct_data.get('snippets'):
    snippet = doc.derived_struct_data['snippets'][0].get('snippet', snippet)
print(f"Snippet Extraction: {snippet_logic} -> '{snippet[:100]}...'")

# c) Source Link
link_logic = "result.document.derived_struct_data.get('link', 'No Link Found')"
link = doc.derived_struct_data.get('link', 'No Link Found')
print(f"Link Extraction: {link_logic} -> '{link}'")


print("\n--- SIMULATED MARKDOWN ---")
markdown_string = f"### [{title}]({link})\n\n> {snippet}\n\n---"
print(markdown_string)

print("\n--- VERIFIED CODE SNIPPET ---")
verified_snippet = """
if response.results:
    first_result = response.results[0]
    doc = first_result.document
    
    title = doc.derived_struct_data.get('title', 'No Title Found')
    link = doc.derived_struct_data.get('link', 'No Link Found')
    
    snippet = "No Snippet Found"
    if doc.derived_struct_data.get('snippets'):
        snippet = doc.derived_struct_data['snippets'][0].get('snippet', snippet)
        
    # Example usage:
    print(f"Title: {title}")
    print(f"Link: {link}")
    print(f"Snippet: {snippet}")
"""
print(verified_snippet)
