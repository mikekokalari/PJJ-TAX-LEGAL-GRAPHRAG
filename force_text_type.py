
import os
from google.cloud import storage

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
BUCKET_NAME = "vca-tax-legal-storage"

def force_content_type():
    """
    Iterates through all blobs in a GCS bucket and forces the content_type
    of .md files to 'text/plain'.
    """
    print(f"--- Force-updating content types in bucket: {BUCKET_NAME} ---")

    # 2. Authenticate with project
    try:
        storage_client = storage.Client(project=PROJECT_ID)
    except Exception as e:
        print(f"Failed to create GCS client. Ensure authentication is set up. Error: {e}")
        return

    # 3. Get the bucket
    try:
        bucket = storage_client.get_bucket(BUCKET_NAME)
    except Exception as e:
        print(f"Failed to get bucket '{BUCKET_NAME}'. Error: {e}")
        return

    # 4. List ALL blobs (files) in the bucket
    blobs = bucket.list_blobs()
    
    print("Starting update process...")
    updated_count = 0
    total_processed = 0

    # 5. Loop through them
    for blob in blobs:
        total_processed += 1
        # Check if the filename ends with .md
        if blob.name.endswith(".md"):
            try:
                # Set blob.content_type
                blob.content_type = "text/plain"
                # Call blob.patch() to save the change
                blob.patch()
                updated_count += 1
                
                # Print "Fixed: [filename]" for every 100th file
                if updated_count % 100 == 0:
                    print(f"  Fixed: {updated_count} files so far...")

            except Exception as e:
                print(f"  - Failed to update {blob.name}: {e}")
    
    print(f"\nProcessed {total_processed} total files.")
    print(f"Updated {updated_count} .md files.")
    # 6. Print "All files updated to text/plain." at the end.
    print("All .md files updated to text/plain.")

if __name__ == "__main__":
    force_content_type()
