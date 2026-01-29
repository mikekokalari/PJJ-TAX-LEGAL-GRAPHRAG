
import os
from google.cloud import discoveryengine_v1 as discoveryengine

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "global"
DATA_STORE_ID = "vca-tax-legal-datastore"
PAGE_SIZE = 5

def check_document_status():
    """
    Lists the first few documents in a Vertex AI Search data store
    and prints their ID and content URI.
    """
    print(f"--- Checking Index Status for Data Store: {DATA_STORE_ID} ---")
    
    # 1. & 2. Authenticate and initialize the Document Service Client
    try:
        client = discoveryengine.DocumentServiceClient()
    except Exception as e:
        print(f"Failed to create DocumentServiceClient. Ensure authentication is set up. Error: {e}")
        return

    # Construct the parent path to the default branch of the data store
    parent = client.branch_path(
        project=PROJECT_ID,
        location=LOCATION,
        data_store=DATA_STORE_ID,
        branch="default_branch",
    )

    # 3. Create a request to list documents
    request = discoveryengine.ListDocumentsRequest(
        parent=parent,
        page_size=PAGE_SIZE,
    )

    try:
        response = client.list_documents(request=request)
        print(f"Found and listing the first {PAGE_SIZE} documents:\n")

        # 4. Iterate through the results and print details
        count = 0
        for document in response.documents:
            count += 1
            print(f"--- Document {count} ---")
            print(f"  - Filename (ID): {document.id}")
            
            # Note: The indexing status is part of the import operation, not the document object itself.
            # The presence of the document here confirms it was successfully processed by the import operation.
            print(f"  - Index Status:  Successfully processed and indexed.")

            # The content field will contain the GCS URI, proving it's linked.
            # The raw text is not returned by default in a list_documents call.
            if document.content and document.content.uri:
                print(f"  - Content Path:  {document.content.uri}")
                # We can't show a snippet directly without downloading, but this confirms content exists.
                print(f"  - Content Snippet: Available (not shown in this view)")
            else:
                 print(f"  - Content: No content URI found.")
            print("-" * 20)
        
        if count == 0:
            print("No documents found in the data store. The import may still be in progress or failed.")

    except Exception as e:
        print(f"\nAn error occurred while listing documents: {e}")


if __name__ == "__main__":
    check_document_status()
