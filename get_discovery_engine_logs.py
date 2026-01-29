
import os
from datetime import datetime, timedelta
from google.cloud import logging
from google.api_core.exceptions import GoogleAPIError

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
OPERATION_ID = "projects/878662479366/locations/global/collections/default_collection/dataStores/vca-tax-legal-datastore/branches/0/operations/import-documents-3509277384413625590" # Latest failed operation ID

def get_discovery_engine_import_logs():
    """
    Fetches and prints log entries related to the latest Discovery Engine
    ImportDocuments operation, focusing on errors.
    """
    print("--- Fetching Discovery Engine Import Logs ---")
    
    try:
        client = logging.Client(project=PROJECT_ID)
    except Exception as e:
        print(f"Failed to create Logging Client. Ensure authentication is set up. Error: {e}")
        return
    # Filter for the latest ImportDocuments operation.
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=1) # Look back 1 hour
    
    filter_string = (
        f'resource.type="audited_resource" AND '
        f'protoPayload.methodName="google.cloud.discoveryengine.v1.DocumentService.ImportDocuments"'
    )
    
    print(f"Searching for logs with filter: {filter_string}")
    print(f"Time range: {start_time.isoformat()}Z to {end_time.isoformat()}Z")

    try:
        log_found = False
        for entry in client.list_entries(
            filter_=filter_string,
            order_by="timestamp desc"
        ):
            log_found = True
            print("\n--- Log Entry ---")
            print(f"Timestamp: {entry.timestamp}")
            print(f"Severity: {entry.severity}")
            if entry.proto_payload:
                print(f"Method: {entry.proto_payload.method_name}")
                if entry.proto_payload.status and entry.proto_payload.status.message:
                    print(f"Status Message: {entry.proto_payload.status.message}")
                if entry.proto_payload.response:
                    print(f"Response: {entry.proto_payload.response}")
            if entry.json_payload:
                print(f"JSON Payload: {entry.json_payload}")
            print("-----------------")
        
        if not log_found:
            print(f"No error logs found for operation {OPERATION_ID} with the specified filter.")
            print("This could mean the error is logged under a different severity, or the log entry has aged out.")
            print("Consider checking Cloud Logging UI for broader search if needed.")

    except GoogleAPIError as e:
        print(f"\nAn API error occurred while fetching logs: {e}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    get_discovery_engine_import_logs()
