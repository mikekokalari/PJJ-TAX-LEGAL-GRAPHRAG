import os
import csv
from typing import Dict, Tuple
from pathlib import Path
import logging
import platform

from google.api_core.exceptions import Conflict, GoogleAPICallError
from google.cloud import documentai, storage
from langdetect import detect as detect_language
from langdetect.lang_detect_exception import LangDetectException
import docx
from tqdm import tqdm

# --- Configuration ---
GCS_BUCKET_NAME = "gen-lang-client-0209516002-docai-temp"
GCS_INPUT_PREFIX = "input/"
GCS_OUTPUT_PREFIX = "output/"

PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "us"
PROCESSOR_ID = "e889aea743b9e599"

# --- Constants ---
# UPDATED to include both sources
SOURCE_DIRS = ["raw-tax-legal-db", "data_staging"]
TARGET_DIR = "data/tax_legal_new/"
AUDIT_LOG_FILE = "billing_audit.csv"
ERROR_LOG_FILE = "error_log.csv"
DUPLICATE_LOG_FILE = "duplicate_log.csv" # NEW log file
MAX_INLINE_PAGES = 15

# Files to process
PROCESSABLE_EXTENSIONS = [".pdf", ".docx", ".jpg", ".png"]
SUPPORTED_IMAGE_EXTENSIONS = [".jpeg", ".jpg", ".png", ".gif", ".bmp", ".webp", ".tiff"]

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Helper Functions ---

def get_safe_path(path: str) -> Path:
    """
    Converts a path to an absolute path and prepends the Windows long path
    prefix '\\?\\' if the OS is Windows. Returns a pathlib.Path object.
    """
    abs_path = Path(path).resolve()
    if platform.system() == "Windows":
        return Path(f"\\\\?\\{abs_path}")
    return abs_path

def get_file_mime_type(file_path: Path) -> str or None:
    """Gets the MIME type of a file."""
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return "application/pdf"
    elif ext in SUPPORTED_IMAGE_EXTENSIONS:
        return f"image/{ext[1:]}"
    return None

def clean_filename_for_title(filename: str) -> str:
    """Cleans a filename to be used as a Markdown title."""
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()

def write_markdown_file(output_path: Path, title: str, source_path: str, content: str, status: str):
    """Writes the extracted content to a Markdown file with YAML frontmatter."""
    safe_output_path = get_safe_path(output_path)
    safe_output_path.parent.mkdir(parents=True, exist_ok=True)
    
    language = "unknown"
    if content:
        try:
            if isinstance(content, str) and content.strip():
                language = detect_language(content)
            else:
                language = "no_text_content"
        except LangDetectException:
            logger.warning(f"Could not detect language for {source_path}. Defaulting to 'unknown'.")

    frontmatter = (
        f"---\n"
        f"title: '{title}'\n"
        f"source_path: '{source_path}'\n"
        f"language: '{language}'\n"
        f"docai_status: '{status}'\n"
        f"---\n\n"
    )

    try:
        with open(safe_output_path, "w", encoding="utf-8") as f:
            f.write(frontmatter)
            f.write(content)
    except IOError as e:
        logger.error(f"Failed to write Markdown file {safe_output_path}: {e}")

def extract_text_from_document_ai_response(document: documentai.Document) -> str:
    """Extracts structured text from a Document AI response."""
    # This function remains the same
    text_segments = []
    for page in document.pages:
        for paragraph in page.paragraphs:
            paragraph_text = "".join(
                document.text[segment.start_index: segment.end_index]
                for segment in paragraph.layout.text_anchor.text_segments
            )
            text_segments.append(paragraph_text.strip())
    
    return "\n\n".join(text_segments)

# --- Cloud Setup ---

def setup_gcs_bucket(storage_client: storage.Client):
    """
    Checks if the GCS bucket exists. If not, creates it and sets a 1-day
    auto-delete lifecycle rule.
    """
    try:
        bucket = storage_client.get_bucket(GCS_BUCKET_NAME)
        logger.info(f"GCS Bucket '{GCS_BUCKET_NAME}' already exists.")
    except storage.exceptions.NotFound:
        logger.info(f"GCS Bucket '{GCS_BUCKET_NAME}' not found. Creating it...")
        try:
            bucket = storage_client.create_bucket(GCS_BUCKET_NAME, location=LOCATION)
            logger.info(f"Bucket '{GCS_BUCKET_NAME}' created successfully.")
        except Conflict:
            logger.warning(f"Bucket '{GCS_BUCKET_NAME}' was created by another process. Continuing.")
            bucket = storage_client.get_bucket(GCS_BUCKET_NAME)
        except Exception as e:
            logger.critical(f"Failed to create GCS bucket '{GCS_BUCKET_NAME}': {e}")
            raise

    rule = {"action": {"type": "Delete"}, "condition": {"age": 1}}
    bucket.lifecycle_rules = [rule]
    bucket.patch()
    logger.info(f"Set 1-day auto-delete lifecycle rule on bucket '{GCS_BUCKET_NAME}'.")

# --- Document AI Processing ---
# These functions (process_document_inline, process_documents_batch) remain the same

def process_document_inline(
    docai_client: documentai.DocumentProcessorServiceClient,
    file_path: Path,
    mime_type: str,
) -> documentai.Document or None:
    with open(file_path, "rb") as f:
        content = f.read()

    raw_document = documentai.RawDocument(content=content, mime_type=mime_type)
    request = documentai.ProcessRequest(
        name=docai_client.processor_path(PROJECT_ID, LOCATION, PROCESSOR_ID),
        raw_document=raw_document,
    )
    result = docai_client.process_document(request=request)
    return result.document

def process_documents_batch(
    docai_client: documentai.DocumentProcessorServiceClient,
    storage_client: storage.Client,
    file_path: Path,
    mime_type: str,
) -> documentai.Document or None:
    gcs_input_uri = f"gs://{GCS_BUCKET_NAME}/{GCS_INPUT_PREFIX}{file_path.name}"
    gcs_output_uri = f"gs://{GCS_BUCKET_NAME}/{GCS_OUTPUT_PREFIX}"
    
    bucket = storage_client.get_bucket(GCS_BUCKET_NAME)
    blob = bucket.blob(f"{GCS_INPUT_PREFIX}{file_path.name}")
    blob.upload_from_filename(str(file_path))
    logger.info(f"Uploaded {file_path.name} to {gcs_input_uri}")

    gcs_document = documentai.GcsDocument(gcs_uri=gcs_input_uri, mime_type=mime_type)
    batch_documents_input_config = documentai.BatchDocumentsInputConfig(
        gcs_documents=documentai.GcsDocuments(documents=[gcs_document])
    )
    output_config = documentai.DocumentOutputConfig(
        gcs_output_config={"gcs_uri": gcs_output_uri}
    )
    request = documentai.BatchProcessRequest(
        name=docai_client.processor_path(PROJECT_ID, LOCATION, PROCESSOR_ID),
        input_documents=batch_documents_input_config,
        document_output_config=output_config,
    )

    operation = docai_client.batch_process_documents(request)
    logger.info(f"Started batch op for {file_path.name}. Waiting...")
    operation.result(timeout=1800)
    logger.info("Batch op completed.")
    
    output_blob_prefix = f"{GCS_OUTPUT_PREFIX}{operation.operation.name}/"
    blobs = list(storage_client.list_blobs(GCS_BUCKET_NAME, prefix=output_blob_prefix))
    
    result_blob = next((b for b in blobs if ".json" in b.name), None)
    if not result_blob:
        raise FileNotFoundError(f"Could not find result JSON for op {operation.operation.name}")

    json_string = result_blob.download_as_bytes()
    document = documentai.Document.from_json(json_string, ignore_unknown_fields=True)

    try:
        for b in blobs:
            b.delete()
        logger.info(f"Cleaned up GCS artifacts for {file_path.name}")
    except Exception as e:
        logger.warning(f"Could not clean up GCS artifacts for {file_path.name}: {e}")

    return document

# --- Main File Processors ---

def process_docai_compatible_file(file_path: Path, rel_path: str, docai_client, storage_client):
    """Generic processor for PDF and Image files."""
    page_count = 1
    content = ""
    status = "failed_unknown"
    document = None
    
    mime_type = get_file_mime_type(file_path)
    if not mime_type:
        return "skipped_unsupported_mime", 0
    
    # Simple page count check removed to avoid library dependencies and errors
    # We now rely solely on Document AI's page limit handling
    use_batch = False # Default to inline
    
    try:
        # Heuristic: if file is large, assume it may need batch.
        # This is not perfect but avoids reading the whole PDF.
        if file_path.stat().st_size > 4_000_000: # 4MB threshold
             use_batch = True

        logger.info(f"Processing '{rel_path}' ({'batch' if use_batch else 'inline'})")

        if use_batch:
            document = process_documents_batch(docai_client, storage_client, file_path, mime_type)
        else:
            document = process_document_inline(docai_client, file_path, mime_type)
        
        if document:
            content = extract_text_from_document_ai_response(document)
            page_count = len(document.pages)
            status = "success_docai"
        else:
            status = "failed_docai"

    except GoogleAPICallError as e:
        # Specific handling for page limit errors to attempt batch processing
        if "PAGE_LIMIT_EXCEEDED" in str(e):
             logger.warning(f"Inline processing failed for {rel_path} due to page limit. Retrying as batch.")
             try:
                 document = process_documents_batch(docai_client, storage_client, file_path, mime_type)
                 if document:
                     content = extract_text_from_document_ai_response(document)
                     page_count = len(document.pages)
                     status = "success_docai_batch_retry"
                 else:
                     status = "failed_docai_batch_retry"
             except Exception as batch_e:
                 logger.error(f"Batch retry failed for {rel_path}: {batch_e}")
                 raise batch_e # Re-raise to be caught by main loop
        else:
            raise e # Re-raise other API errors

    output_md_path = Path(TARGET_DIR) / Path(rel_path).with_suffix(".md")
    write_markdown_file(
        output_path=output_md_path,
        title=clean_filename_for_title(file_path.name),
        source_path=rel_path,
        content=content,
        status=status,
    )
    return status, page_count


def process_docx_file(file_path: Path, rel_path: str):
    """Processes a .docx file by extracting text directly."""
    logger.info(f"Processing '{rel_path}' (DOCX direct extraction)")
    try:
        doc = docx.Document(str(file_path))
        content = "\n\n".join([para.text for para in doc.paragraphs if para.text])
        status = "success_direct_extraction"
    except Exception as e:
        logger.error(f"Failed to extract text from DOCX {rel_path}: {e}")
        content = ""
        status = "failed_direct_extraction"
    
    output_md_path = Path(TARGET_DIR) / Path(rel_path).with_suffix(".md")
    write_markdown_file(
        output_path=output_md_path,
        title=clean_filename_for_title(file_path.name),
        source_path=rel_path,
        content=content,
        status=status,
    )
    return status, "N/A"


def main():
    """Main function to orchestrate the dataset build process."""
    # --- Client Initialization ---
    try:
        docai_client = documentai.DocumentProcessorServiceClient()
        storage_client = storage.Client(project=PROJECT_ID)
    except Exception as e:
        logger.critical(f"Failed to initialize Google Cloud clients: {e}")
        return

    # --- Setup ---
    try:
        setup_gcs_bucket(storage_client)
    except Exception as e:
        logger.critical(f"Could not set up GCS bucket. Aborting. Error: {e}")
        return

    Path(TARGET_DIR).mkdir(exist_ok=True)
    
    # --- Collect and Deduplicate Files ---
    # {filename: (full_path, source_dir_name)}
    files_to_process: Dict[str, Tuple[Path, str]] = {}
    
    with open(DUPLICATE_LOG_FILE, "w", newline="", encoding="utf-8") as f_dup:
        dup_writer = csv.writer(f_dup)
        dup_writer.writerow(["filename", "prioritized_source", "discarded_source"])

        logger.info("Scanning source directories and deduplicating...")
        
        # Priority order is reversed: staging is checked last so it overwrites raw
        for source in SOURCE_DIRS:
            source_path = Path(source)
            if not source_path.is_dir():
                logger.warning(f"Source directory '{source}' not found. Skipping.")
                continue

            for root, _, files in os.walk(source_path):
                for name in files:
                    if Path(name).suffix.lower() in PROCESSABLE_EXTENSIONS:
                        file_path = Path(root) / name
                        if name in files_to_process:
                            # Log the duplicate that's being replaced
                            discarded_path, discarded_source = files_to_process[name]
                            dup_writer.writerow([name, str(file_path), str(discarded_path)])
                        
                        # Add or overwrite the entry
                        files_to_process[name] = (file_path, source)

    final_file_list = list(files_to_process.values())
    logger.info(f"Found {len(final_file_list)} unique files to process.")

    # --- Setup Log Files ---
    with open(AUDIT_LOG_FILE, "w", newline="", encoding="utf-8") as f_audit, \
         open(ERROR_LOG_FILE, "w", newline="", encoding="utf-8") as f_error:
        
        audit_writer = csv.writer(f_audit)
        audit_writer.writerow(["Filename", "Page_Count", "Status"])
        
        error_writer = csv.writer(f_error)
        error_writer.writerow(["Filename", "Error"])

        # --- Process Files ---
        with tqdm(total=len(final_file_list), desc="Processing Documents") as pbar:
            for file_path, source_dir_name in final_file_list:
                # Use a relative path from the original source for clean output structure
                rel_path = str(file_path.relative_to(Path(source_dir_name)))
                pbar.set_postfix_str(rel_path, refresh=True)

                file_ext = file_path.suffix.lower()
                
                try:
                    status, page_count = "unknown", 0

                    if file_ext == ".docx":
                        status, page_count = process_docx_file(file_path, rel_path)
                    
                    elif file_ext in ('.pdf', '.jpg', '.png'):
                        status, page_count = process_docai_compatible_file(file_path, rel_path, docai_client, storage_client)
                    
                    else:
                        # This case should ideally not be hit due to pre-filtering
                        status = "skipped_unsupported"
                        page_count = 0
                    
                    audit_writer.writerow([rel_path, page_count, status])

                except Exception as e:
                    logger.error(f"CRITICAL FAILURE on {rel_path}: {e}", exc_info=False)
                    error_writer.writerow([rel_path, str(e)])
                    audit_writer.writerow([rel_path, 0, f"critical_failure"])
                
                pbar.update(1)

    logger.info("--- Script Finished ---")
    logger.info(f"Output is in: {TARGET_DIR}")
    logger.info(f"Logs are at: {AUDIT_LOG_FILE}, {ERROR_LOG_FILE}, {DUPLICATE_LOG_FILE}")

if __name__ == "__main__":
    main()