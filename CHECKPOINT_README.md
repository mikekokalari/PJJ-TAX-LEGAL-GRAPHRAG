# Project Checkpoint

This document summarizes the current state of the data processing project.

## Data Folders

- **Source (`raw-tax-legal-db/`)**: Contains `4,050` files.
- **Golden Dataset (`data/tax_legal/`)**: Contains `2,879` processed files.

## Scripts Inventory

- **`consolidate_data_folders.py`**: Swaps the old data folder with the new 'golden' dataset.
- **`export_results_to_desktop.py`**: Copies key log files and a sample to the Desktop for review.
- **`generate_checkpoint.py`**: Generates this checkpoint summary file.
- **`generate_status_report.py`**: Generates a general project status report.
- **`scripts/build_rag_dataset.py`**: Main ingestion pipeline to process documents with Document AI.
- **`scripts/convert_legacy_docs.py`**: Converts legacy .doc files to a modern format.
- **`unzip_all_archives.py`**: Recursively finds and extracts all .zip archives.

## Log Analysis

- **Total Pages Processed**: Column 'pages_processed' not found
- **Total Errors Logged**: 295

## Next Steps

1. **Consolidate Folders**: If noted above, run the consolidation script.
2. **Vectorize Data**: Proceed with vectorizing the golden dataset for the RAG pipeline.
