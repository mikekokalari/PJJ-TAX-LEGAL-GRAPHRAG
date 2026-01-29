import os

# --- Configuration ---
SOURCE_DIR = "raw-tax-legal-db"
GOLDEN_DIR = os.path.join("data", "tax_legal")
FAILURES_DIR = "processing_failures"
LOG_FILE = "copy_failures_log.md"

def log_copy_failures():
    """
    Identifies files that failed to be copied, attempts to access them to
    diagnose the error, and logs the results to a Markdown file.
    """
    print("--- Starting to Log File Copy Failures ---")

    # --- 1. Identify files that exist in source but not in destinations ---
    source_files_map = {}
    if os.path.isdir(SOURCE_DIR):
        for root, _, files in os.walk(SOURCE_DIR):
            for name in files:
                source_files_map[name] = os.path.join(root, name)

    golden_files_set = set()
    if os.path.isdir(GOLDEN_DIR):
        for root, _, files in os.walk(GOLDEN_DIR):
            for name in files:
                if name.endswith('.md'):
                    golden_files_set.add(name[:-3])

    failures_files_set = set()
    if os.path.isdir(FAILURES_DIR):
        failures_files_set.update(os.listdir(FAILURES_DIR))

    source_keys = set(source_files_map.keys())
    unaccounted_files = source_keys - golden_files_set - failures_files_set
    
    print(f"Found {len(unaccounted_files)} unaccounted-for files to analyze.")

    if not unaccounted_files:
        print("No copy failures to log.")
        return

    # --- 2. Attempt to access each file and capture the error ---
    error_logs = []
    for filename in sorted(list(unaccounted_files)):
        full_path = source_files_map.get(filename)
        error_message = "File path not found in source map."
        if full_path:
            try:
                os.stat(full_path)
                error_message = "No error on access, but file was not copied."
            except OSError as e:
                error_message = f"`{e}`"
            except Exception as e:
                error_message = f"An unexpected error occurred: `{e}`"
        
        error_logs.append((filename, error_message))

    # --- 3. Generate the Markdown log file ---
    print(f"Generating log file: '{LOG_FILE}'")
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        # 4. Add header note
        f.write("# Log of File Copy Failures\n\n")
        f.write("The following files were found in the source directory (`raw-tax-legal-db/`) but could not be located in the final dataset (`data/tax_legal/`) or the `processing_failures/` directory. This indicates they failed to be copied during the extraction step.\n\n")
        f.write("A common reason for this is the total file path exceeding the Windows `MAX_PATH` limit (260 characters), which can cause standard file operations to fail silently or with an OS error.\n\n")
        f.write("---\n\n")
        
        # List each filename and its error
        for filename, error in error_logs:
            f.write(f"- **File**: `{filename}`\n")
            f.write(f"  - **Captured Error**: {error}\n\n")

    print(f"Log generation complete. Analyzed and logged {len(error_logs)} file errors.")

if __name__ == "__main__":
    log_copy_failures()