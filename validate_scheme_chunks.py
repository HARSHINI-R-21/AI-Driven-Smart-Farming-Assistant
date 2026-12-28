
import json
import os

FILE = "chunked_data/government_scheme_chunks.json"

required_fields = [
    "crop",
    "topic",
    "source",
    "source_pdf_page",
    "region",
    "section",
    "text",
    "include_in_retrieval"
]

with open(FILE, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("===== GOVERNMENT SCHEME JSON VALIDATION =====")

print("Total chunks:", len(chunks))

missing_fields = []
empty_text = []
invalid_flags = []
invalid_pages = []
duplicates = []

seen = set()

for i, chunk in enumerate(chunks, start=1):

    for field in required_fields:
        if field not in chunk:
            missing_fields.append((i, field))

    if not chunk.get("text", "").strip():
        empty_text.append(i)

    if not isinstance(chunk.get("include_in_retrieval"), bool):
        invalid_flags.append(i)

    page = chunk.get("source_pdf_page")
    if page is not None and (
        not isinstance(page, int) or page <= 0
    ):
        invalid_pages.append(i)

    text = chunk.get("text", "").strip()
    if text in seen:
        duplicates.append(i)
    seen.add(text)

print("\nMissing fields:", missing_fields)
print("Empty text chunks:", empty_text)
print("Invalid retrieval flags:", invalid_flags)
print("Invalid source pages:", invalid_pages)
print("Duplicate text chunks:", duplicates)

enabled = sum(
    1 for c in chunks
    if c.get("include_in_retrieval") is True
)

disabled = sum(
    1 for c in chunks
    if c.get("include_in_retrieval") is False
)

print("\nRetrieval enabled:", enabled)
print("Retrieval disabled:", disabled)

print("\n===== RESULT =====")

if not any([
    missing_fields,
    empty_text,
    invalid_flags,
    invalid_pages,
    duplicates
]):
    print("SUCCESS: All structural checks passed.")
else:
    print("WARNING: Issues found. Review the results.")

print("\nFile size:", os.path.getsize(FILE), "bytes")
