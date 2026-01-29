import os
from google.api_core.exceptions import AlreadyExists
from google.cloud import discoveryengine_v1 as discoveryengine

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "global"  # Use "global" for Data Stores
DATA_STORE_ID = "vca-tax-legal-datastore"
DATA_STORE_DISPLAY_NAME = "VCA Tax & Legal Documents"
GCS_BUCKET_NAME = "vca-tax-legal-storage"

def create_data_store(client):
    """Creates a new Vertex AI Search Data Store if it doesn't exist."""
    
    parent = client.collection_path(
        project=PROJECT_ID, location=LOCATION, collection="default_collection"
    )
    
    data_store = discoveryengine.DataStore(
        display_name=DATA_STORE_DISPLAY_NAME,
        industry_vertical="GENERIC",
        solution_types=[discoveryengine.SolutionType.SOLUTION_TYPE_SEARCH],
        content_config=discoveryengine.DataStore.ContentConfig.CONTENT_REQUIRED,
    )
    
    request = discoveryengine.CreateDataStoreRequest(
        parent=parent,
        data_store=data_store,
        data_store_id=DATA_STORE_ID,
    )
    
    try:
        operation = client.create_data_store(request=request)
        print("Creating new data store... (This may take a moment)")
        created_store = operation.result()
        print(f"Data store '{created_store.display_name}' created successfully.")
        return created_store
    except AlreadyExists:
        print(f"Data store '{DATA_STORE_ID}' already exists. Retrieving it.")
        datastore_path = client.data_store_path(
            project=PROJECT_ID, location=LOCATION, data_store=DATA_STORE_ID
        )
        return client.get_data_store(name=datastore_path)
    except Exception as e:
        print(f"An error occurred during data store creation: {e}")
        return None


def import_documents(client, data_store_name):
    """Triggers an import operation to index documents from GCS."""
    
    # Correct parent path format for DocumentServiceClient
    # data_store_name is like projects/PROJECT_NUMBER/locations/LOCATION/dataStores/DATA_STORE_ID
    parent = f"{data_store_name}/branches/default_branch"
    
    gcs_uri = f"gs://{GCS_BUCKET_NAME}/*"
    
    gcs_source = discoveryengine.GcsSource(
        input_uris=[gcs_uri], data_schema="content"
    )

    request = discoveryengine.ImportDocumentsRequest(
        parent=parent, # This is 'parent' now, using the correctly constructed path
        gcs_source=gcs_source,
        #INCREMENTAL adds new files, FULL replaces all content
        reconciliation_mode=discoveryengine.ImportDocumentsRequest.ReconciliationMode.INCREMENTAL,
    )

    try:
        operation = client.import_documents(request=request)
        print("Starting document import operation...")
        return operation
    except Exception as e:
        print(f"An error occurred during document import: {e}")
        return None

def main():
    """Main function to build the Vertex AI Search engine."""
    print("--- Building Vertex AI Search Engine ---")
    
    # 1. Initialize the necessary clients
    # This uses Application Default Credentials (ADC)
    data_store_client = discoveryengine.DataStoreServiceClient()
    document_client = discoveryengine.DocumentServiceClient()

    # 2. Create the Data Store
    data_store = create_data_store(data_store_client)
    
    if not data_store:
        print("Aborting: Data store could not be created or retrieved.")
        return

    # 3. Trigger the import operation
    import_operation = import_documents(document_client, data_store.name)

    if not import_operation:
        print("Aborting: Document import could not be started.")
        return

    # 4. Print the Operation ID
    print(f"\nSuccessfully started import process.")
    print(f"Track the progress with this Operation ID:")
    print(f"  {import_operation.operation.name}")


if __name__ == "__main__":
    main()
