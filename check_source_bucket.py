from google.cloud import storage
import sys

# Configure project and bucket
PROJECT_ID = "gen-lang-client-0209516002"
BUCKET_NAME = "gen-lang-client-0209516002-docai-temp"

def list_bucket_files():
    print(f"--- Listing files in gs://{BUCKET_NAME} ---")
    try:
        storage_client = storage.Client(project=PROJECT_ID)
        blobs = storage_client.list_blobs(BUCKET_NAME)
        
        found_count = 0
        for blob in blobs:
            if "2025" in blob.name or "181" in blob.name or "69" in blob.name:
                print(f"FOUND: {blob.name}")
                found_count += 1
            
        if found_count == 0:
            print("No files matching '2025', '181', or '69' found in the bucket.")
        else:
            print(f"Total relevant files found: {found_count}")

    except Exception as e:
        print(f"Error listing bucket: {e}")

if __name__ == "__main__":
    list_bucket_files()
