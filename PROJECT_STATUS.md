# RAG Project Status Report


## 1. Raw Data Status

- **Source Directory:** `raw-tax-legal-db`
  - `.pdf` files: 1660
  - `.doc` files: 1055
  - `.docx` files: 1198
  - `.zip` files: 23
- **Staging Directory:** `data_staging` exists with 119 files.

## 2. Conversion Status

- Conversion script `scripts/convert_legacy_docs.py` found.
- Found 19 `.doc` files without a matching `.docx` file. Conversion may be incomplete.

## 3. Ingestion Status

- **Ingested Documents:** Found 2825 markdown files in `data/tax_legal_new`.

- **Billing Audit (`billing_audit.csv`):**
  - Recent Activity (last 5 lines):
    ```
    "OneDrive_1_11-20-2025 (1) (1)\__Immigration\Covid19 related guidances\10943_BYT-MT_v Hướng dẫn y tế phòng, chống dịch COVID-19 đối với người được phép nhập cảnh vào Việt Nam làm việc ngắn ngày (dưới 14 ngày)..doc_Error.txt",0,skipped_unsupported_file_type
    OneDrive_1_11-20-2025 (1) (1)\__VAT\CV 2023\OL10225 IRC truoc ND18 thi input VAT truoc thoi diem EPE status duoc hoan thue.pdf_Error.txt,0,skipped_unsupported_file_type
    OneDrive_1_11-20-2025 (1) (1)\__VAT\E-Invoice\CV1316-2022-CTBNI-TTHT Thoi diem xuat hoa don DT XK cua EPE la thoi diem hoan thanh thu tuc hai quan.pdf_Error.txt,0,skipped_unsupported_file_type
    OneDrive_1_11-20-2025 (1) (1)\__VAT\E-Invoice\CV1882-2022-CTTNG-TTHT Thoi diem xuat hoa don DT XK cua EPE la thoi diem chuyen giao so huu.pdf_Error.txt,0,skipped_unsupported_file_type
    OneDrive_1_11-20-2025 (1) (1)\__VAT\E-Invoice\CV4267_D7TD_220715_Hoa don cua FB ko dc khau tru VAT.pdf_Error.txt,0,skipped_unsupported_file_type
    ```

- **Error Log (`error_log.csv`):**
  - Top 3 Error Types:
    - **11 times:** `400 Document pages in non-imageless mode exceed the limit: 15 got 24. Try using imageless mode to increase the limit to 30. [reason: "PAGE_LIMIT_EXCEEDED"
domain: "documentai.googleapis.com"
metadata {
  key: "pages"
  value: "24"
}
metadata {
  key: "page_limit"
  value: "30"
}
]`
    - **11 times:** `400 Document pages in non-imageless mode exceed the limit: 15 got 17. Try using imageless mode to increase the limit to 30. [reason: "PAGE_LIMIT_EXCEEDED"
domain: "documentai.googleapis.com"
metadata {
  key: "pages"
  value: "17"
}
metadata {
  key: "page_limit"
  value: "30"
}
]`
    - **9 times:** `400 Document pages in non-imageless mode exceed the limit: 15 got 19. Try using imageless mode to increase the limit to 30. [reason: "PAGE_LIMIT_EXCEEDED"
domain: "documentai.googleapis.com"
metadata {
  key: "pages"
  value: "19"
}
metadata {
  key: "page_limit"
  value: "30"
}
]`
## 4. Script Inventory

- Found the following Python scripts:
  - `generate_status_report.py`
  - `unzip_all_archives.py`
  - `scripts\build_rag_dataset.py`
  - `scripts\convert_legacy_docs.py`