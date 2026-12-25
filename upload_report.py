import os
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient

load_dotenv()

conn_str = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
blob_service = BlobServiceClient.from_connection_string(conn_str)
container = blob_service.get_container_client("qa-reports")

for filename in ["contract_001_test.json", "qa_report.csv"]:
    if os.path.exists(filename):
        with open(filename, "rb") as data:
            container.upload_blob(name=filename, data=data, overwrite=True)
        print(f"[OK] Завантажено у qa-reports/{filename}")
