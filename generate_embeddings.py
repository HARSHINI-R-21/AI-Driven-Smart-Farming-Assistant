
import json
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent
CHUNK_DIR = BASE_DIR / "chunked_data"

# Approved crop datasets
FILES = [
    "tomato_topic_chunks.json",
    "potato_topic_chunks.json",
    "wheat_topic_chunks.json"
]

all_chunks = []

print("=" * 55)
print("AGRICULTURAL CHUNK PREPARATION")
print("=" * 55)

for filename in FILES:
    file_path = CHUNK_DIR / filename

    print(f"\nReading: {filename}")

    with open(file_path, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    enabled_count = 0

    for index, chunk in enumerate(chunks):
        if chunk.get("include_in_retrieval") is not True:
            continue

        # Tomato, Potato and Wheat use the "text" field
        content = chunk.get("text", "").strip()

        if not content:
            print(f"WARNING: Empty content in {filename}, chunk {index}")
            continue

        # Build a unique ID
        chunk_id = (
            f"{chunk.get('crop', 'UNKNOWN').upper()}_{index + 1:03d}"
        )

        # Prepare metadata
        metadata = {
            "crop": str(chunk.get("crop", "Unknown")),
            "topic": str(chunk.get("topic", "Unknown")),
            "source": str(chunk.get("source", "Unknown")),
            "region": str(chunk.get("region", "Not specified")),
            "source_pdf_page": int(chunk.get("source_pdf_page", 0)),
            "section": str(chunk.get("section", "Not specified")),
        }

        all_chunks.append({
            "id": chunk_id,
            "text": content,
            "metadata": metadata
        })

        enabled_count += 1

    print("Total chunks:", len(chunks))
    print("Approved chunks added:", enabled_count)

# Save prepared chunks
output_path = BASE_DIR / "prepared_chunks.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(all_chunks, file, indent=4, ensure_ascii=False)

print("\n" + "=" * 55)
print("PREPARATION SUMMARY")
print("=" * 55)
print("Total approved chunks:", len(all_chunks))
print("Output file:", output_path)
print("SUCCESS: Approved chunks prepared.")
