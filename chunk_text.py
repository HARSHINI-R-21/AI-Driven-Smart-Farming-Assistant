
import re
import json

input_file = "extracted_text/Rice_Cultivation_ICAR_01_cleaned.txt"
output_file = "chunked_data/rice_chunks.json"

# Create output folder
import os
os.makedirs("chunked_data", exist_ok=True)

# Read cleaned text
with open(input_file, "r", encoding="utf-8") as file:
    text = file.read()

# Split text using page headings
sections = re.split(r"--- PAGE \d+ ---", text)

chunks = []

for section in sections:
    section = section.strip()

    if len(section) > 100:
        chunks.append({
            "crop": "Rice",
            "source": "ICAR-CRRI Technology Bulletin No. 259",
            "content": section
        })

# Save chunks as JSON
with open(output_file, "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("Chunking completed!")
print("Total chunks:", len(chunks))
print("Saved at:", output_file)
