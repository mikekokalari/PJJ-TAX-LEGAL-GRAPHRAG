
import os
import shutil

# --- Configuration ---
SOURCE_DIR = "raw-tax-legal-db"
GOLDEN_DIR = os.path.join("data", "tax_legal")
FAILURES_DIR = "processing_failures"

def extract_failures():
    """
    Compares the source directory with the golden dataset, identifies any files
    that were not processed, and copies them to a 'failures' directory.
    """
    print("--- Starting Extraction of Processing Failures ---")
    
    # --- 1. Setup ---
    if not os.path.isdir(SOURCE_DIR):
        print(f"Error: Source directory not found at '{SOURCE_DIR}'")
        return
        
    if not os.path.isdir(GOLDEN_DIR):
        print(f"Error: Golden dataset directory not found at '{GOLDEN_DIR}'")
        return

    os.makedirs(FAILURES_DIR, exist_ok=True)
    print(f"Failures will be copied to: '{FAILURES_DIR}'")

    # --- 2. Scan Directories ---
    # Create a map of {basename: full_path} for all files in the source directory
    source_files_map = {}
    print(f"Scanning source directory: '{SOURCE_DIR}'...")
    for root, _, files in os.walk(SOURCE_DIR):
        for name in files:
            source_files_map[name] = os.path.join(root, name)

    # Create a set of basenames for all processed files in the golden dataset
    # by stripping the '.md' extension.
    golden_files_set = set()
    print(f"Scanning golden dataset: '{GOLDEN_DIR}'...")
    for root, _, files in os.walk(GOLDEN_DIR):
        for name in files:
            if name.endswith('.md'):
                original_name = name[:-3]
                golden_files_set.add(original_name)

    # --- 3. Identify Missing Files ---
    source_filenames = set(source_files_map.keys())
    missing_files = source_filenames - golden_files_set
    
    failure_count = len(missing_files)
    print(f"\nComparison complete.")
    print(f"Total files in source: {len(source_filenames)}")
    print(f"Total files in golden dataset: {len(golden_files_set)}")
    print(f"Total processing failures found: {failure_count}")

    if not missing_files:
        print("\nNo failures found. The golden dataset is up-to-date with the source.")
        return
        
    # --- 4. Copy Missing Files ---
    print(f"\nCopying {failure_count} missing files to '{FAILURES_DIR}'...")
    copied_count = 0
    for filename in sorted(list(missing_files)): # Sorted for deterministic output
        source_path = source_files_map[filename]
        dest_path = os.path.join(FAILURES_DIR, filename)
        try:
            # Using copy2 to preserve file metadata
            shutil.copy2(source_path, dest_path)
            copied_count += 1
        except IOError as e:
            print(f"  - ERROR copying '{filename}': {e}")
            
    print(f"\nExtraction complete. Successfully copied {copied_count} of {failure_count} failures.")

if __name__ == "__main__":
    extract_failures()
