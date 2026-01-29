# Troubleshooting Log: Vertex AI Search Indexing Failure
**Date:** January 4, 2026
**Project:** VCA Tax & Legal RAG System
**Component:** Vertex AI Search (Data Store)

## 1. The Problem
We attempted to import ~2,400 Markdown (`.md`) files from a Google Cloud Storage bucket into a Vertex AI Data Store.
* **Symptom:** The import operation would start ("Indexing in progress...") but fail silently or with a generic "Indexing failed" message in the Python client.
* **Initial Diagnosis Attempts:** We suspected IAM permission issues or "wildcard" path errors in the URI.

## 2. The Investigation
* **Permissions Check:** We verified the "Discovery Engine Service Account" had `roles/storage.objectViewer`. This was correct, yet indexing still failed.
* **Logs Analysis:** The standard "Audit Logs" were empty. We had to dig into the **Vertex AI Search Activity Tab** in the Cloud Console to find the real error.
* **The Smoking Gun:** The error message finally revealed:
    > `field 'content.mime_type' must be one of [..., text/plain, ...], got "text/markdown"`

## 3. The Root Cause
Vertex AI Search (in "Unstructured" mode) is strict about MIME types. It identified the files as `text/markdown` based on the `.md` extension, but for this specific configuration, it rejected them, demanding `text/plain`.

## 4. The Solution
We attempted to force the Content-Type metadata to `text/plain` while keeping the `.md` extension, but Vertex AI continued to reject them based on the extension.

**The Fix:**
1.  **Rename Files:** We wrote a Python script (`rename_to_txt.py`) to rename all `*.md` files to `*.txt`.
2.  **Re-Import:** We targeted `gs://bucket/*.txt` for the import.
3.  **Result:** Success. The system accepted the `.txt` files immediately.

## 5. Lessons for Future (Spanner/Databases)
* **File Extensions Matter:** For storage-based ingestion, the extension dictates how Google "sees" the file.
* **Service Accounts:** Always verify the "robot" has access to the data *before* running scripts.
* **Console vs. CLI:** When the CLI gives generic errors, the Cloud Console UI often hides the specific "red flag" error message.