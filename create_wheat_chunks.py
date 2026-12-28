
import os
import re
import json

input_file = "Wheat_Curated_Text.txt"
output_file = os.path.join(
    "chunked_data", "wheat_topic_chunks.json"
)

SOURCE = (
    "ICAR – Directorate of Wheat Research (DWR), "
    "Wheat Cultivation in India – Pocket Guide"
)

MAX_CHARS = 1800

os.makedirs("chunked_data", exist_ok=True)

with open(input_file, "r", encoding="utf-8") as file:
    lines = file.readlines()

chunks = []
current_topic = ""
current_section = ""
paragraphs = []
seen_chunks = set()
retrieval_enabled = False


def clean_heading(text):
    return re.sub(
        r"^\d+(?:\.\d+)*\.?\s*", "", text
    ).strip()


def save_paragraphs():
    global paragraphs

    if not paragraphs:
        return

    text = "\n\n".join(paragraphs).strip()
    paragraphs = []

    # Ignore formatting separators and standalone labels.
    if text in ["---", "According to the ICAR publication:",
                "Management practices:"]:
        return

    if not current_topic or not current_section:
        return

    if not text:
        return

    # Avoid exact duplicate chunks within the same section.
    key = (current_topic, current_section, text)
    if key in seen_chunks:
        return

    seen_chunks.add(key)

    parts = []

    while len(text) > MAX_CHARS:
        split_at = text.rfind("\n\n", 0, MAX_CHARS)

        if split_at < 1:
            split_at = text.rfind(". ", 0, MAX_CHARS)

        if split_at < 1:
            split_at = MAX_CHARS

        parts.append(text[:split_at].strip())
        text = text[split_at:].strip()

    if text:
        parts.append(text)

    for part in parts:
        chunks.append({
            "crop": "Wheat",
            "topic": current_topic,
            "source": SOURCE,
            "source_pdf_page": 0,
            "region": "India (zone-specific details retained in text)",
            "section": current_section,
            "text": part,
            "include_in_retrieval": retrieval_enabled
        })


for line in lines:
    stripped = line.strip()

    if not stripped:
        save_paragraphs()
        continue

    if stripped.startswith("## "):
        save_paragraphs()

        current_topic = clean_heading(stripped[3:])
        current_section = current_topic

        retrieval_enabled = (
            "quality note" not in current_topic.lower()
        )
        continue

    if stripped.startswith("### "):
        save_paragraphs()

        current_section = clean_heading(stripped[4:])

        retrieval_enabled = (
            "quality note" not in current_section.lower()
        )
        continue

    if stripped.startswith("# "):
        save_paragraphs()
        continue

    # Ignore document metadata before the first main topic.
    if not current_topic:
        continue

    paragraphs.append(stripped)

save_paragraphs()

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Wheat topic chunks regenerated successfully!")
print("Total chunks:", len(chunks))
print("Output file:", output_file)
print("Metadata and formatting separators excluded.")
print("Quality notes excluded from retrieval.")
