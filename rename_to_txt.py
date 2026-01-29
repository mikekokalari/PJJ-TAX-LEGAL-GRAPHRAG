import os
from google.cloud import storage

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
BUCKET_NAME = "vca-tax-legal-storage"

def rename_files_in_bucket():
    """
    Iterates through all blobs in a GCS bucket and renames .md files to .txt.
    Rename is a copy + delete operation in GCS.
    """
    print(f"--- Renaming .md files to .txt in bucket: {BUCKET_NAME} ---")

    # 1. Authenticate with project
    try:
        storage_client = storage.Client(project=PROJECT_ID)
    except Exception as e:
        print(f"Failed to create GCS client. Error: {e}")
        return

    # 2. Get the bucket
    try:
        bucket = storage_client.get_bucket(BUCKET_NAME)
    except Exception as e:
        print(f"Failed to get bucket '{BUCKET_NAME}'. Error: {e}")
        return

    # 3. List all blobs (files) first to avoid issues with modifying during iteration
    print("Listing all files in the bucket...")
    blobs_to_process = list(bucket.list_blobs())
    print(f"Found {len(blobs_to_process)} files to check.")

    renamed_count = 0
    # 4. Loop through them
    for blob in blobs_to_process:
        # If a file ends with .md
        if blob.name.endswith(".md"):
            try:
                # Create a copy with the same name but ending in .txt
                new_name = os.path.splitext(blob.name)[0] + ".txt"
                new_blob = bucket.copy_blob(blob, bucket, new_name)

                # Set the content type on the new blob just in case
                new_blob.content_type = "text/plain"
                new_blob.patch()

                # Delete the old .md file
                blob.delete()
                
                renamed_count += 1
                # Print "Renamed: [filename]" for every 20th file
                if renamed_count % 20 == 0:
                    print(f"  Renamed: {renamed_count} files so far...")
            
            except Exception as e:
                print(f"  - Failed to rename {blob.name}: {e}")

    print("\n-------------------------------------------------")
    # 5. Print "All files successfully renamed to .txt" at the end.
    print(f"All {renamed_count} files successfully renamed to .txt")
    print("-------------------------------------------------")


if __name__ == "__main__":
    rename_files_in_bucket()
