
import csv
from collections import Counter
from urllib.parse import urlparse

FILE = "Farming_data.csv"

required_fields = [
    "ID", "Topic", "Category", "Crop_Type",
    "Subtopic", "Information", "Source_Name",
    "Source_URL", "Publication_Date", "Date_Accessed",
    "Verification_Status", "Quality_Notes"
]

with open(FILE, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    actual_fields = reader.fieldnames
    rows = list(reader)

print("===== FARMING DATA VALIDATION =====")

print("\nTotal records:", len(rows))

print("\n===== HEADER CHECK =====")
print("Missing columns:", [
    field for field in required_fields
    if field not in (actual_fields or [])
])

print("\n===== MISSING FIELD CHECK =====")
missing = []

for i, row in enumerate(rows, start=2):
    for field in required_fields:
        if field not in row or not str(row[field] or "").strip():
            missing.append((i, field))

print("Missing fields:", len(missing))

for item in missing:
    print("CSV row", item[0], "-", item[1])

print("\n===== ID CHECK =====")
ids = [row["ID"].strip() for row in rows]
id_counts = Counter(ids)

duplicates = [x for x, count in id_counts.items() if count > 1]
print("Duplicate IDs:", duplicates)

invalid_ids = [x for x in ids if not x.isdigit()]
print("Invalid IDs:", invalid_ids)

print("\n===== DUPLICATE RECORD CHECK =====")
seen = set()
duplicate_rows = []

for i, row in enumerate(rows, start=2):
    key = tuple(
        (row.get(field) or "").strip()
        for field in required_fields
        if field != "ID"
    )
    if key in seen:
        duplicate_rows.append(i)
    seen.add(key)

print("Duplicate content rows:", duplicate_rows)

print("\n===== URL CHECK =====")
invalid_urls = []

for i, row in enumerate(rows, start=2):
    url = (row.get("Source_URL") or "").strip()
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        invalid_urls.append(i)

print("Invalid URLs:", invalid_urls)

print("\n===== TOPIC SUMMARY =====")
topics = Counter(row["Topic"].strip() for row in rows)
for topic, count in topics.items():
    print(topic, ":", count)

print("\n===== GOVERNMENT SCHEME SUMMARY =====")
schemes = [
    row for row in rows
    if "government scheme" in row["Topic"].lower()
]

print("Government scheme records:", len(schemes))

print("\n===== VERIFICATION STATUS =====")
statuses = Counter(
    row["Verification_Status"].strip()
    for row in rows
)
for status, count in statuses.items():
    print(status, ":", count)

print("\n===== VALIDATION COMPLETED =====")
