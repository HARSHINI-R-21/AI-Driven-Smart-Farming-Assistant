
import csv
import json
import os

CSV_FILE = "Farming_data.csv"
OUTPUT_DIR = "chunked_data"
OUTPUT_FILE = os.path.join(
    OUTPUT_DIR, "government_scheme_chunks.json"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

chunks = []

with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:

        if row["Topic"].strip().lower() != "government scheme":
            continue

        chunk = {
            "crop": row["Crop_Type"].strip(),
            "topic": row["Category"].strip(),
            "source": row["Source_Name"].strip(),
            "source_pdf_page": None,
            "region": "India",
            "section": row["Subtopic"].strip(),
            "text": row["Information"].strip(),
            "include_in_retrieval": False
        }

        chunks.append(chunk)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("===== GOVERNMENT SCHEME CHUNKING =====")
print("Total scheme chunks created:", len(chunks))
print("Retrieval enabled:", sum(
    1 for chunk in chunks
    if chunk["include_in_retrieval"]
))
print("Retrieval disabled:", sum(
    1 for chunk in chunks
    if not chunk["include_in_retrieval"]
))
print("Output file:", OUTPUT_FILE)
print("SUCCESS: Scheme chunking completed.")
