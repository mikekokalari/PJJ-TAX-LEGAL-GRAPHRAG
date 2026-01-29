
import os
import shutil

# --- Configuration ---
OLD_DATA_DIR = os.path.join("data", "tax_legal")
NEW_DATA_DIR = os.path.join("data", "tax_legal_new")
SOURCE_DIR = "raw-tax-legal-db"
FAILURES_DIR = "processing_failures"
FILE_COUNT_THRESHOLD = 1000

def find_and_copy_failures(source_dir, golden_dir, failures_dir):
    """
    Compares source to golden, finds missing files, and copies them to a failures directory.
    """
    print(f"\n--- Comparing '{source_dir}' with '{golden_dir}' to find failures ---")
    os.makedirs(failures_dir, exist_ok=True)

    # 1. Get all source file paths and their base names
    source_files_map = {}
    for root, _, files in os.walk(source_dir):
        for name in files:
            source_files_map[name] = os.path.join(root, name)
    
    # 2. Get all golden file base names (by stripping '.md')
    golden_files_set = set()
    if os.path.exists(golden_dir):
        for root, _, files in os.walk(golden_dir):
            for name in files:
                if name.endswith('.md'):
                    # Assumes the format is original_filename.md
                    original_name = name[:-3]
                    golden_files_set.add(original_name)

    # 3. Find the difference
    source_filenames = set(source_files_map.keys())
    missing_files = source_filenames - golden_files_set
    
    print(f"Found {len(source_filenames)} source files and {len(golden_files_set)} processed files.")

    if not missing_files:
        print("No missing files found. All source files have been processed.")
        return

    print(f"Found {len(missing_files)} files in source that are missing from the golden dataset.")
    print(f"Copying these files to '{failures_dir}' for review...")

    # 4. Copy the missing files
    copied_count = 0
    for filename in missing_files:
        source_path = source_files_map[filename]
        dest_path = os.path.join(failures_dir, filename)
        try:
            shutil.copy2(source_path, dest_path) # copy2 preserves metadata
            copied_count += 1
        except IOError as e:
            print(f"  - Error copying '{filename}': {e}")
            
    print(f"Successfully copied {copied_count} files.")


def count_files_in_directory(path):
    """Recursively counts all files within a given directory."""
    if not os.path.isdir(path):
        return 0
    count = 0
    for _, _, files in os.walk(path):
        count += len(files)
    return count

def consolidate_directories():
    """
    Verifies file counts, then replaces the old data directory with the new one.
    """
    print("--- Starting Data Consolidation Process ---")

    # --- 1. Verification ---
    old_file_count = count_files_in_directory(OLD_DATA_DIR)
    new_file_count = count_files_in_directory(NEW_DATA_DIR)

    print(f"File count in '{OLD_DATA_DIR}': {old_file_count}")
    print(f"File count in '{NEW_DATA_DIR}': {new_file_count}")

    # --- Safety Check ---
    if new_file_count <= FILE_COUNT_THRESHOLD:
        print(f"\nERROR: Safety check failed. '{NEW_DATA_DIR}' has {new_file_count} files, which is not more than the threshold of {FILE_COUNT_THRESHOLD}.")
        print("Aborting operation. No changes were made.")
        return

    print(f"\nSafety check passed. '{NEW_DATA_DIR}' has enough files to proceed.")

    # --- New Step: Find and copy processing failures ---
    find_and_copy_failures(SOURCE_DIR, NEW_DATA_DIR, FAILURES_DIR)

    # --- 2. The Swap Operation ---
    try:
        # Delete the old directory
        if os.path.exists(OLD_DATA_DIR):
            print(f"Deleting old directory: '{OLD_DATA_DIR}'...")
            shutil.rmtree(OLD_DATA_DIR)
            print("...Deletion successful.")
        else:
            print(f"Notice: Old directory '{OLD_DATA_DIR}' does not exist. Skipping deletion.")

        # Rename the new directory
        print(f"Renaming '{NEW_DATA_DIR}' to '{OLD_DATA_DIR}'...")
        os.rename(NEW_DATA_DIR, OLD_DATA_DIR)
        print("...Rename successful.")

        # --- 3. Output ---
        print("\nCleanup Complete. Your golden dataset is now at data/tax_legal/")

    except (OSError, IOError) as e:
        print(f"\nAn error occurred during the file operation: {e}")
        print("The data folders might be in an inconsistent state. Please review them manually.")

if __name__ == "__main__":
    consolidate_directories()
