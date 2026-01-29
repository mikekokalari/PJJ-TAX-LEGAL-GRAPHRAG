
import os
import csv
from collections import Counter
import glob

def generate_status_report():
    """
    Analyzes the project directory to generate a markdown status report.
    """
    report_lines = ["# RAG Project Status Report\n\n"]

    # 1. Raw Data Status
    report_lines.append("## 1. Raw Data Status\n")
    raw_data_dir = 'raw-tax-legal-db'
    if os.path.exists(raw_data_dir):
        file_types = Counter(file.split('.')[-1].lower() for file in os.listdir(raw_data_dir))
        
        extensions_to_count = ['pdf', 'doc', 'docx', 'zip']
        
        file_counts = {ext: 0 for ext in extensions_to_count}
        
        for root, _, files in os.walk(raw_data_dir):
            for f in files:
                ext = f.split('.')[-1].lower()
                if ext in file_counts:
                    file_counts[ext] += 1

        report_lines.append(f"- **Source Directory:** `{raw_data_dir}`")
        for ext, count in file_counts.items():
            report_lines.append(f"  - `.{ext}` files: {count}")
    else:
        report_lines.append("- `raw-tax-legal-db/` directory not found.\n")

    staging_dir = 'data_staging'
    if os.path.exists(staging_dir):
        staged_files_count = sum(len(files) for _, _, files in os.walk(staging_dir))
        report_lines.append(f"- **Staging Directory:** `{staging_dir}` exists with {staged_files_count} files.\n")
    else:
        report_lines.append(f"- **Staging Directory:** `{staging_dir}` does not exist (unzipping may not have run).\n")

    # 2. Conversion Status
    report_lines.append("## 2. Conversion Status\n")
    conversion_script = 'scripts/convert_legacy_docs.py'
    if os.path.exists(conversion_script):
        report_lines.append(f"- Conversion script `{conversion_script}` found.")
    else:
        report_lines.append(f"- Conversion script `{conversion_script}` not found.")

    unconverted_docs = []
    for root, _, files in os.walk(raw_data_dir):
        for file in files:
            if file.lower().endswith('.doc'):
                docx_equivalent = file + 'x'
                if not os.path.exists(os.path.join(root, docx_equivalent)):
                    unconverted_docs.append(os.path.join(root, file))
    
    if not unconverted_docs:
        report_lines.append("- All `.doc` files appear to have a corresponding `.docx` file.\n")
    else:
        report_lines.append(f"- Found {len(unconverted_docs)} `.doc` files without a matching `.docx` file. Conversion may be incomplete.\n")


    # 3. Ingestion Status
    report_lines.append("## 3. Ingestion Status\n")
    ingestion_dir = 'data/tax_legal_new'
    if os.path.exists(ingestion_dir):
        md_files = glob.glob(os.path.join(ingestion_dir, '**/*.md'), recursive=True)
        report_lines.append(f"- **Ingested Documents:** Found {len(md_files)} markdown files in `{ingestion_dir}`.")
    else:
        report_lines.append(f"- **Ingested Documents:** Directory `{ingestion_dir}` not found.")

    billing_audit = 'billing_audit.csv'
    if os.path.exists(billing_audit):
        with open(billing_audit, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            report_lines.append(f"\n- **Billing Audit (`{billing_audit}`):**")
            report_lines.append("  - Recent Activity (last 5 lines):")
            report_lines.append("    ```")
            for line in lines[-5:]:
                report_lines.append("    " + line.strip())
            report_lines.append("    ```")
    else:
        report_lines.append(f"\n- **Billing Audit:** `{billing_audit}` not found.")

    error_log = 'error_log.csv'
    if os.path.exists(error_log):
        with open(error_log, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None) # skip header
            errors = [row[1] for row in reader if row]
            error_counts = Counter(errors)
            report_lines.append(f"\n- **Error Log (`{error_log}`):**")
            if error_counts:
                report_lines.append("  - Top 3 Error Types:")
                for error, count in error_counts.most_common(3):
                    report_lines.append(f"    - **{count} times:** `{error.strip()}`")
            else:
                report_lines.append("  - No errors logged.")
    else:
        report_lines.append(f"\n- **Error Log:** `{error_log}` not found.\n")


    # 4. Script Inventory
    report_lines.append("## 4. Script Inventory\n")
    scripts = glob.glob('*.py') + glob.glob('scripts/*.py')
    if scripts:
        report_lines.append("- Found the following Python scripts:")
        for script in scripts:
            report_lines.append(f"  - `{script}`")
    else:
        report_lines.append("- No Python scripts found in the root or `scripts/` directory.\n")


    # Write report
    with open('PROJECT_STATUS.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print("Successfully generated 'PROJECT_STATUS.md'")


if __name__ == '__main__':
    generate_status_report()
