
import time
from google.cloud import discoveryengine_v1 as discoveryengine
from google.api_core.exceptions import GoogleAPIError

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "global"
DATA_STORE_ID = "vca-tax-legal-datastore"
GCS_BUCKET_NAME = "vca-tax-legal-storage"
TEST_FILE_NAME = "1 - Preamble and Chapter 1.md"
POLLING_INTERVAL_SECONDS = 10

def trigger_single_file_import(client, parent_path):
    """Triggers an import operation for a single file."""
    gcs_uri = f"gs://{GCS_BUCKET_NAME}/{TEST_FILE_NAME}"
    print(f"Starting single file import from GCS URI: {gcs_uri}")
    
    gcs_source = discoveryengine.GcsSource(
        input_uris=[gcs_uri], data_schema="content"
    )

    request = discoveryengine.ImportDocumentsRequest(
        parent=parent_path,
        gcs_source=gcs_source,
        reconciliation_mode=discoveryengine.ImportDocumentsRequest.ReconciliationMode.INCREMENTAL,
    )

    try:
        operation = client.import_documents(request=request)
        print("Successfully triggered new import operation.")
        return operation
    except Exception as e:
        print(f"An error occurred during document import: {e}")
        return None

def monitor_operation(client, operation_name):
    """Monitors a long-running operation until it completes."""
    print(f"\n--- Monitoring Operation ---")
    print(f"Operation ID: {operation_name}")
    print(f"Polling every {POLLING_INTERVAL_SECONDS} seconds...")

    while True:
        try:
            operation = client.get_operation(request={"name": operation_name})
            if operation.done:
                if operation.error:
                    print("\nFAILURE: Indexing failed!")
                    print(f"Error details: {operation.error.message}")
                else:
                    print("\nSUCCESS: Indexing Complete!")
                    print(f"Operation result: {operation.response}")
                break
            else:
                print("Indexing in progress...")
        except GoogleAPIError as e:
            print(f"\nAn API error occurred while monitoring: {e}")
            break
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
            break
        time.sleep(POLLING_INTERVAL_SECONDS)

def main():
    """Main function to trigger and monitor the single file import."""
    
    client = discoveryengine.DocumentServiceClient()
    parent_path = client.branch_path(
        project=PROJECT_ID,
        location=LOCATION,
        data_store=DATA_STORE_ID,
        branch="default_branch",
    )

    import_operation = trigger_single_file_import(client, parent_path)
    
    if not import_operation or not import_operation.operation.name:
        print("Could not start import operation. Aborting.")
        return

    monitor_operation(client, import_operation.operation.name)

if __name__ == "__main__":
    main()
