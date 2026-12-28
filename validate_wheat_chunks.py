
import json
import os
from collections import Counter

file_path = os.path.join(
    "chunked_data", "wheat_topic_chunks.json"
)

with open(file_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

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

missing_fields = []
empty_text = []
invalid_crop = []
invalid_flags = []
invalid_pages = []
duplicate_text = []

seen_text = set()

for index, chunk in enumerate(chunks, start=1):

    for field in required_fields:
        if field not in chunk:
            missing_fields.append((index, field))

    if not chunk.get("text", "").strip():
        empty_text.append(index)

    if chunk.get("crop") != "Wheat":
        invalid_crop.append(index)

    if not isinstance(chunk.get("include_in_retrieval"), bool):
        invalid_flags.append(index)

    page = chunk.get("source_pdf_page")
    if not isinstance(page, int) or page < 0:
        invalid_pages.append(index)

    text = chunk.get("text", "").strip()
    if text:
        if text in seen_text:
            duplicate_text.append(index)
        seen_text.add(text)

print("\n===== WHEAT DATASET VALIDATION =====")
print("Total chunks:", len(chunks))
print("Missing fields:", len(missing_fields))
print("Empty text chunks:", len(empty_text))
print("Incorrect crop labels:", len(invalid_crop))
print("Invalid retrieval flags:", len(invalid_flags))
print("Invalid source page values:", len(invalid_pages))
print("Duplicate text chunks:", len(duplicate_text))

print("\n===== TOPIC DISTRIBUTION =====")
topic_counts = Counter(
    chunk.get("topic", "MISSING") for chunk in chunks
)

for topic, count in topic_counts.items():
    print(topic, ":", count)

print("\n===== RETRIEVAL STATUS =====")
retrieval_counts = Counter(
    chunk.get("include_in_retrieval") for chunk in chunks
)

for status, count in retrieval_counts.items():
    print(status, ":", count)

if any([
    missing_fields,
    empty_text,
    invalid_crop,
    invalid_flags,
    invalid_pages,
    duplicate_text
]):
    print("\nValidation completed with issues. Review required.")
else:
    print("\nBasic structural validation passed!")

print("\nNote: source page 0 is a temporary unmapped-page marker.")
print("Agricultural accuracy and retrieval suitability need separate review.")
