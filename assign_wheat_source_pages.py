import json

input_file = "chunked_data/wheat_topic_chunks.json"
output_file = "chunked_data/wheat_topic_chunks.json"

with open(input_file, "r", encoding="utf-8") as f:
    chunks = json.load(f)

# Chunk numbers are one-based.
page_mapping = {
    1: 6,
    2: 11, 3: 11, 4: 12,
    5: 13, 6: 13, 7: 13, 8: 13,
    9: 13, 10: 13, 11: 13, 12: 13,
    13: 13, 14: 13, 15: 13, 16: 13,
    17: 14, 18: 14,
    19: 0,
    20: 14, 21: 14, 22: 14,
    23: 14, 24: 15, 25: 15, 26: 14,
    27: 15, 28: 15, 29: 15,
    30: 16, 31: 16, 32: 16,
    33: 16, 34: 16, 35: 17,
    36: 0,
    37: 17, 38: 17,
    39: 18, 40: 18, 41: 18, 42: 18,
    43: 18, 44: 18,
    45: 0, 46: 0,
    47: 18, 48: 19, 49: 19, 50: 20, 51: 19,
    52: 21, 53: 21,
    54: 22, 55: 22,
    56: 22, 57: 22,
    58: 22, 59: 22,
    60: 23, 61: 23,
    62: 23, 63: 23, 64: 27,
    65: 24, 66: 24, 67: 24, 68: 24, 69: 24,
    70: 24, 71: 24, 72: 24, 73: 24,
    74: 24, 75: 25, 76: 25, 77: 25, 78: 25,
    79: 25, 80: 25, 81: 25, 82: 25,
    83: 25, 84: 25, 85: 25, 86: 25,
    87: 32, 88: 32,
    89: 33, 90: 33,
    91: 33, 92: 33, 93: 33, 94: 33, 95: 33,
    96: 0, 97: 0, 98: 0
}

if len(chunks) != 98:
    raise ValueError(
        f"Expected 98 chunks, but found {len(chunks)}. "
        "No changes were made."
    )

for chunk_number, chunk in enumerate(chunks, start=1):
    if chunk_number not in page_mapping:
        raise ValueError(
            f"Missing page mapping for chunk {chunk_number}"
        )

    chunk["source_pdf_page"] = page_mapping[chunk_number]

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(chunks, f, indent=4, ensure_ascii=False)

print("Wheat source-page mapping completed!")
print("Total chunks:", len(chunks))
print("Unmapped content chunks:",
      sum(
          1 for c in chunks
          if c["source_pdf_page"] == 0
          and c["include_in_retrieval"]
      ))
print("Output:", output_file)