
import json
from pathlib import Path

input_file = Path("chunked_data/tomato_topic_chunks.json")
output_file = Path("chunked_data/tomato_topic_chunks.json")

with input_file.open("r", encoding="utf-8") as file:
    chunks = json.load(file)

# Correct manually reviewed topic labels.
corrections = {
    3: "Physiological Disorder Management",
    4: "Disease and Pest Management",
    6: "Intercropping and Border Crops",
    9: "Integrated Pest and Disease Management",
    12: "Nutrient Management",
    13: "Fruit Quality Management",
    19: "Nursery Preparation",
    21: "Crop Maintenance",
    22: "Disease Management",
    26: "Nutrient Management",
    30: "Variety Selection and Transplanting",
    31: "Editorial Safety Note"
}

for chunk_number, topic in corrections.items():
    chunks[chunk_number - 1]["topic"] = topic

# Keep editorial notes for documentation,
# but exclude them from farmer-facing retrieval.
for chunk in chunks:
    chunk["include_in_retrieval"] = (
        chunk["topic"] != "Editorial Safety Note"
    )

with output_file.open("w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Topic corrections completed!")
print("Total chunks:", len(chunks))
print("Farmer-facing chunks:", sum(
    1 for chunk in chunks
    if chunk["include_in_retrieval"]
))
print("Editorial notes:", sum(
    1 for chunk in chunks
    if not chunk["include_in_retrieval"]
))
