
import os
import glob
import concurrent.futures
from google.cloud import storage
from google.api_core.exceptions import Conflict

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
BUCKET_NAME = "vca-tax-legal-storage"
LOCAL_DATA_DIR = "data/tax_legal/"
MAX_WORKERS = os.cpu_count() or 4 # Use CPU count for parallelization, default to 4

def create_bucket_if_not_exists(client, bucket_name):
    """Creates a GCS bucket if it does not already exist."""
    try:
        bucket = client.create_bucket(bucket_name)
        print(f"Bucket '{bucket_name}' created successfully.")
        return bucket
    except Conflict:
        print(f"Bucket '{bucket_name}' already exists.")
        return client.get_bucket(bucket_name)
    except Exception as e:
        print(f"Error creating or getting bucket: {e}")
        return None

def upload_blob(bucket, source_file_path):
    """Uploads a single file to the GCS bucket."""
    try:
        destination_blob_name = os.path.basename(source_file_path)
        blob = bucket.blob(destination_blob_name)
        blob.upload_from_filename(source_file_path)
        return source_file_path # Return path on success
    except Exception as e:
        print(f"  - Failed to upload {source_file_path}: {e}")
        return None # Return None on failure

def main():
    """
    Main function to create a GCS bucket and upload files in parallel.
    """
    print(f"--- Starting GCS Upload Process ---")
    print(f"Project ID: {PROJECT_ID}")
    print(f"Bucket Name: {BUCKET_NAME}")

    # 1. Initialize GCS client
    try:
        storage_client = storage.Client(project=PROJECT_ID)
    except Exception as e:
        print(f"Failed to create GCS client. Ensure you are authenticated. Error: {e}")
        return

    # 2. Create the bucket if it doesn't exist
    bucket = create_bucket_if_not_exists(storage_client, BUCKET_NAME)
    if not bucket:
        return

    # 3. Get list of local files to upload
    files_to_upload = glob.glob(os.path.join(LOCAL_DATA_DIR, "*.md"))
    local_file_count = len(files_to_upload)
    if local_file_count == 0:
        print("No files found in 'data/tax_legal/' to upload.")
        return
        
    print(f"Found {local_file_count} files to upload.")

    # 4. Upload files in parallel
    print(f"Uploading files using up to {MAX_WORKERS} parallel workers...")
    successful_uploads = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Create a future for each upload task
        future_to_file = {executor.submit(upload_blob, bucket, file_path): file_path for file_path in files_to_upload}
        
        for future in concurrent.futures.as_completed(future_to_file):
            result = future.result()
            if result:
                successful_uploads += 1

    print("Upload process finished.")

    # 5. Verify the upload count
    print("\n--- Verification ---")
    print(f"Local files found: {local_file_count}")
    print(f"Successfully uploaded: {successful_uploads}")

    if successful_uploads == local_file_count:
        print("Success: All files were uploaded successfully.")
    else:
        print(f"Warning: {local_file_count - successful_uploads} files failed to upload. Check logs above for details.")

if __name__ == "__main__":
    main()
