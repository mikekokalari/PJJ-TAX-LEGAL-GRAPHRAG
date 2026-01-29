import os
import glob
import csv

def count_files(path):
    """Recursively counts all files in a directory."""
    if not os.path.isdir(path):
        return 0
    return sum(len(files) for _, _, files in os.walk(path))

def get_script_description(script_path):
    """Provides a one-line description for a given script path."""
    script_name = os.path.basename(script_path)
    descriptions = {
        "build_rag_dataset.py": "Main ingestion pipeline to process documents with Document AI.",
        "convert_legacy_docs.py": "Converts legacy .doc files to a modern format.",
        "unzip_all_archives.py": "Recursively finds and extracts all .zip archives.",
        "export_results_to_desktop.py": "Copies key log files and a sample to the Desktop for review.",
        "consolidate_data_folders.py": "Swaps the old data folder with the new 'golden' dataset.",
        "generate_status_report.py": "Generates a general project status report.",
        "generate_checkpoint.py": "Generates this checkpoint summary file."
    }
    return descriptions.get(script_name, "A utility script.")

def analyze_logs():
    """Analyzes billing and error logs for key metrics."""
    total_pages = "Not found"
    total_errors = "Not found"

    # Analyze billing_audit.csv
    if os.path.exists("billing_audit.csv"):
        try:
            with open("billing_audit.csv", "r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                if headers:
                    # Find the 'pages_processed' column index
                    try:
                        pages_col_index = headers.index("pages_processed")
                        last_row = None
                        # Efficiently get the last row
                        for row in reader:
                            last_row = row
                        if last_row and last_row[pages_col_index].isdigit():
                            total_pages = f"{int(last_row[pages_col_index]):,}"
                        else:
                             total_pages = "Could not read last value"
                    except ValueError:
                        total_pages = "Column 'pages_processed' not found"
                else:
                    total_pages = "File is empty"
        except Exception:
            total_pages = "Error reading file"


    # Analyze error_log.csv
    if os.path.exists("error_log.csv"):
        try:
            with open("error_log.csv", "r", newline="", encoding="utf-8") as f:
                # Count lines, subtract 1 for the header
                num_errors = sum(1 for row in f) - 1
                total_errors = f"{max(0, num_errors):,}" # Ensure it's not negative
        except Exception:
            total_errors = "Error reading file"
            
    return total_pages, total_errors


def generate_checkpoint():
    """Generates a markdown file summarizing the project state."""
    
    # 1. Analyze Data Folders
    raw_db_count = count_files("raw-tax-legal-db")
    golden_db_count = count_files("data/tax_legal")
    needs_consolidation = os.path.exists("data/tax_legal_new")

    # 2. Analyze Scripts
    script_paths = glob.glob("*.py") + glob.glob("scripts/*.py")

    # 3. Analyze Logs
    total_pages, total_errors = analyze_logs()

    # 4. Output to CHECKPOINT_README.md
    with open("CHECKPOINT_README.md", "w", encoding="utf-8") as f:
        f.write("# Project Checkpoint\n\n")
        f.write("This document summarizes the current state of the data processing project.\n\n")

        f.write("## Data Folders\n\n")
        f.write(f"- **Source (`raw-tax-legal-db/`)**: Contains `{raw_db_count:,}` files.\n")
        f.write(f"- **Golden Dataset (`data/tax_legal/`)**: Contains `{golden_db_count:,}` processed files.\n")
        if needs_consolidation:
            f.write("\n> **Note:** A `data/tax_legal_new/` folder exists. The `consolidate_data_folders.py` script should be run to finalize the dataset.\n")

        f.write("\n## Scripts Inventory\n\n")
        for script_path in sorted(script_paths):
            description = get_script_description(script_path)
            f.write(f"- **`{script_path.replace(os.sep, '/')}`**: {description}\n")

        f.write("\n## Log Analysis\n\n")
        f.write(f"- **Total Pages Processed**: {total_pages}\n")
        f.write(f"- **Total Errors Logged**: {total_errors}\n")

        f.write("\n## Next Steps\n\n")
        f.write("1. **Consolidate Folders**: If noted above, run the consolidation script.\n")
        f.write("2. **Vectorize Data**: Proceed with vectorizing the golden dataset for the RAG pipeline.\n")

    print("Checkpoint saved to CHECKPOINT_README.md")

if __name__ == "__main__":
    generate_checkpoint()
