
import os
import zipfile
import shutil
import csv

SOURCE_DIR = 'raw-tax-legal-db'
STAGING_DIR = 'data_staging'
BAD_ZIP_LOG = 'bad_zip_log.csv'

def main():
    """
    Recursively finds and extracts all zip archives from the source directory
    into a flat staging directory, handling nested zips and logging errors.
    """
    if os.path.exists(STAGING_DIR):
        shutil.rmtree(STAGING_DIR)
    os.makedirs(STAGING_DIR, exist_ok=True)

    zip_files_to_process = []
    for root, _, files in os.walk(SOURCE_DIR):
        for file in files:
            if file.endswith('.zip'):
                zip_files_to_process.append(os.path.join(root, file))

    initial_zip_count = len(zip_files_to_process)
    extracted_doc_count = 0
    bad_zips = []

    processed_zips = set()

    while zip_files_to_process:
        zip_path = zip_files_to_process.pop(0)
        
        if zip_path in processed_zips:
            continue
        processed_zips.add(zip_path)

        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Handle potential Vietnamese characters in filenames
                for member in zip_ref.infolist():
                    try:
                        # Attempt to decode with UTF-8, fallback to cp437
                        member.filename = member.filename.encode('cp437').decode('utf-8')
                    except (UnicodeEncodeError, UnicodeDecodeError):
                        pass # If it fails, leave it as is, zipfile will handle it.
                
                extract_path = os.path.join(STAGING_DIR)
                zip_ref.extractall(extract_path)
                
                for extracted_file in zip_ref.namelist():
                    extracted_doc_count += 1
                    full_extracted_path = os.path.join(extract_path, extracted_file)
                    if extracted_file.endswith('.zip'):
                        if os.path.exists(full_extracted_path):
                            zip_files_to_process.append(full_extracted_path)


        except zipfile.BadZipFile:
            bad_zips.append(zip_path)
        except Exception as e:
            bad_zips.append(f"{zip_path} (Error: {e})")


    # Cleanup empty directories in staging
    for dirpath, dirnames, filenames in os.walk(STAGING_DIR, topdown=False):
        if not dirnames and not filenames:
            os.rmdir(dirpath)

    # Log bad zip files
    if bad_zips:
        with open(BAD_ZIP_LOG, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['corrupted_zip_file'])
            for bad_zip in bad_zips:
                writer.writerow([bad_zip])

    print(f"Found {initial_zip_count} initial zip files.")
    print(f"Extracted {extracted_doc_count} total files and folders to '{STAGING_DIR}'.")
    if bad_zips:
        print(f"Logged {len(bad_zips)} corrupted or problematic zip files to '{BAD_ZIP_LOG}'.")

if __name__ == '__main__':
    main()
