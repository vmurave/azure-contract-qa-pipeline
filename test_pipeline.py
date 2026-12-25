import os
import json
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

STORAGE_CONN = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
DI_ENDPOINT = os.getenv("AZURE_DI_ENDPOINT")
DI_KEY = os.getenv("AZURE_DI_KEY")
CONTAINER_NAME = "raw-contracts"

blob_service = BlobServiceClient.from_connection_string(STORAGE_CONN)
container = blob_service.get_container_client(CONTAINER_NAME)

di_client = DocumentIntelligenceClient(
    endpoint=DI_ENDPOINT,
    credential=AzureKeyCredential(DI_KEY),
)

pdf_blobs = [b.name for b in container.list_blobs() if b.name.lower().endswith(".pdf")]
print(f"Знайдено PDF у '{CONTAINER_NAME}': {pdf_blobs}")

for blob_name in pdf_blobs:
    print(f"\nОбробка: {blob_name}...")
    pdf_bytes = container.get_blob_client(blob_name).download_blob().readall()

    poller = di_client.begin_analyze_document(
        model_id="prebuilt-read",
        body=pdf_bytes,
    )
    result = poller.result()

    out_name = blob_name.replace(".pdf", ".json")
    with open(out_name, "w", encoding="utf-8") as f:
        json.dump(
            {"file": blob_name, "pages": len(result.pages), "content": result.content},
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"Готово! Сторінок: {len(result.pages)} → збережено у {out_name}")