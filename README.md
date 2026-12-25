# Azure Contract QA Pipeline

End-to-end demo pipeline for automated quality assurance of B2B PDF contracts using Azure cloud services (`Germany West Central` region for GDPR compliance).

## Architecture
`Azure Blob Storage (raw-contracts)` -> `Azure Document Intelligence (prebuilt-read)` -> `Python QA Validation` -> `Azure Blob Storage (qa-reports)`

## Pipeline Scripts
1. `test_pipeline.py` — Downloads PDF contracts from Azure Blob Storage, runs OCR via Azure Document Intelligence, and saves structured JSON.
2. `evaluate_qa.py` — Extracts key fields, validates business rules (`Net + VAT == Gross`), compares against `golden_dataset.csv`, and generates `qa_report.csv`.
3. `upload_report.py` — Uploads processed JSON and QA reports back to the `qa-reports` container.

## Sample Output
- Field-level Accuracy: `7/7 (100.0%)`
- Business Rule (`Net + VAT == Gross`): `48000.0 + 9120.0 == 57120.0` (`OK`)

## Setup
```bash
pip install azure-storage-blob azure-ai-documentintelligence python-dotenv pandas
```

Create a `.env` file (excluded from Git via `.gitignore`):
```env
AZURE_STORAGE_CONNECTION_STRING=...
AZURE_DI_ENDPOINT=...
AZURE_DI_KEY=...
```

Run:
```bash
python3 test_pipeline.py
python3 evaluate_qa.py
python3 upload_report.py
```
