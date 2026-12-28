import json

file_path = "chunked_data/wheat_topic_chunks.json"

with open(file_path, "r", encoding="utf-8") as f:
    chunks = json.load(f)

mapped = 0
unmapped_retrieval = []
quality_notes = []

for i, chunk in enumerate(chunks, start=1):
    page = chunk["source_pdf_page"]

    if chunk["include_in_retrieval"]:
        if page > 0:
            mapped += 1
        else:
            unmapped_retrieval.append(i)
    else:
        quality_notes.append(i)

print("===== SOURCE PAGE VERIFICATION =====")
print("Total chunks:", len(chunks))
print("Retrieval chunks with mapped pages:", mapped)
print("Retrieval chunks without mapped pages:",
      unmapped_retrieval)
print("Non-retrieval quality notes:", quality_notes)

if not unmapped_retrieval and mapped == 91:
    print("\nSUCCESS: All retrieval chunks have page references.")
else:
    print("\nWARNING: Please review the page mapping.")