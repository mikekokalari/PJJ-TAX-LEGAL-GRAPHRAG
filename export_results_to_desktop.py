
import os
import shutil
import random
import glob

# --- Configuration ---
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
SOURCE_DIR = os.getcwd()
MD_SOURCE_DIR = os.path.join(SOURCE_DIR, "data", "tax_legal_new")

# --- Files to find and copy ---
billing_audit_file = "billing_audit.csv"
error_log_file = "error_log.csv"
sample_md_file_dest = "SAMPLE_EXTRACT.md"

def find_and_copy_files():
    """
    Locates specified project result files, selects a random markdown sample,
    and copies them to the user's Desktop.
    """
    print("Starting file export process...")

    # --- 1. Locate and copy CSV files ---
    files_to_copy = [billing_audit_file, error_log_file]
    for file_name in files_to_copy:
        source_path = os.path.join(SOURCE_DIR, file_name)
        if os.path.exists(source_path):
            print(f"Copying '{file_name}' to Desktop...")
            shutil.copy(source_path, DESKTOP_PATH)
        else:
            print(f"Warning: '{file_name}' not found in the project directory.")

    # --- 2. Find one random .md file ---
    md_files_pattern = os.path.join(MD_SOURCE_DIR, "*.md")
    all_md_files = glob.glob(md_files_pattern)

    if not all_md_files:
        print(f"Error: No .md files found in '{MD_SOURCE_DIR}'. Cannot copy a sample.")
        return

    random_md_sample_path = random.choice(all_md_files)
    destination_md_path = os.path.join(DESKTOP_PATH, sample_md_file_dest)

    # --- 3. Copy and 4. Rename the sample file ---
    print(f"Copying random sample '{os.path.basename(random_md_sample_path)}' as '{sample_md_file_dest}'...")
    shutil.copy(random_md_sample_path, destination_md_path)

    # --- 5. Print completion message ---
    print("\nDone! Files are on your Desktop.")

if __name__ == "__main__":
    find_and_copy_files()
