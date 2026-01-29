import time
from google.cloud import discoveryengine

# The Operation ID we are tracking
OPERATION_NAME = "projects/878662479366/locations/global/collections/default_collection/dataStores/vca-tax-legal-datastore/branches/0/operations/import-documents-13413063150947715765"

def monitor():
    print(f"Monitoring Operation: {OPERATION_NAME}")
    client = discoveryengine.DocumentServiceClient()
    
    while True:
        # Check operation status
        operation = client.get_operation(request={"name": OPERATION_NAME})
        
        if operation.done:
            print("\nSUCCESS: Indexing Complete!")
            if operation.error:
                print(f"Error details: {operation.error}")
            break
            
        print("Indexing in progress... (checking again in 10s)")
        time.sleep(10)

if __name__ == "__main__":
    monitor()