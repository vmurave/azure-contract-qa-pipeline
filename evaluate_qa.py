import json
import re
import pandas as pd

FIELDS = [
    "contract_id",
    "effective_date",
    "end_date",
    "net_amount",
    "vat_amount",
    "gross_amount",
    "notice_period_months",
]

def extract_fields(text: str) -> dict:
    def find(pattern):
        m = re.search(pattern, text, re.IGNORECASE)
        return m.group(1).strip() if m else None

    return {
        "contract_id": find(r"Contract ID\):\s*([A-Z0-9-]+)"),
        "effective_date": find(r"Effective Date\):\s*(\d{2}\.\d{2}\.\d{4})"),
        "end_date": find(r"End Date\):\s*(\d{2}\.\d{2}\.\d{4})"),
        "net_amount": find(r"\(Netto\):\s*([\d.,]+)\s*EUR"),
        "vat_amount": find(r"MwSt\.\):\s*([\d.,]+)\s*EUR"),
        "gross_amount": find(r"\(Brutto\):\s*([\d.,]+)\s*EUR"),
        "notice_period_months": find(r"Kuendigungsfrist betraegt\s*(\d+)\s*Monate"),
    }

def to_float(de_number: str):
    if not de_number:
        return None
    return float(de_number.replace(".", "").replace(",", "."))

golden = pd.read_csv("golden_dataset.csv", dtype=str)

results = []
correct = 0
total = 0

for _, row in golden.iterrows():
    json_file = row["file"]
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    extracted = extract_fields(data["content"])

    print(f"\n=== Файл: {json_file} ===")
    for field in FIELDS:
        expected = str(row[field]).strip()
        actual = str(extracted.get(field)).strip()
        is_match = expected == actual
        total += 1
        if is_match:
            correct += 1
        status = "OK" if is_match else "FAIL"
        print(f"  [{status}] {field}: expected='{expected}' | actual='{actual}'")
        results.append({
            "file": json_file,
            "field": field,
            "expected": expected,
            "actual": actual,
            "match": is_match,
        })

    # Бізнес-правило: Net + VAT == Gross
    net = to_float(extracted.get("net_amount"))
    vat = to_float(extracted.get("vat_amount"))
    gross = to_float(extracted.get("gross_amount"))
    if None not in (net, vat, gross):
        math_ok = abs((net + vat) - gross) < 0.01
        print(f"  [{'OK' if math_ok else 'FAIL'}] Rule (Net + VAT == Gross): {net} + {vat} == {gross}")

accuracy = (correct / total * 100) if total else 0
print(f"\n>>> Field-level Accuracy: {correct}/{total} ({accuracy:.1f}%)")

pd.DataFrame(results).to_csv("qa_report.csv", index=False)
print(">>> Звіт збережено у qa_report.csv")