
import re
import json
import os

input_file = "extracted_text/Rice_Cultivation_ICAR_01_cleaned.txt"
output_file = "chunked_data/rice_topic_chunks.json"

os.makedirs("chunked_data", exist_ok=True)

with open(input_file, "r", encoding="utf-8") as file:
    text = file.read()

# Separate the document into pages
pages = re.split(r"--- PAGE \d+ ---", text)

topic_names = {
    1: "Rice Variety Information",
    2: "Land Preparation and Seed Treatment",
    3: "Fertilizer and Weed Management",
    4: "Plant Protection and Harvesting"
}

chunks = []

for page_number, page_text in enumerate(pages, start=1):
    page_text = page_text.strip()

    if page_text:
        chunks.append({
            "chunk_id": f"RICE_{page_number:03d}",
            "crop": "Rice",
            "topic": topic_names.get(page_number, "General Rice Information"),
            "source": "ICAR-CRRI Technology Bulletin No. 259",
            "source_file": "Rice_Cultivation_ICAR_01.pdf",
            "language": "English",
            "region": "CR Dhan 108 bulletin; regional applicability must be checked",
            "content": page_text
        })

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Topic-based chunking completed!")
print("Total chunks:", len(chunks))
print("Output:", output_file)
