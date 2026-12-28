
import json
from pathlib import Path
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "prepared_chunks.json"
OUTPUT_FILE = BASE_DIR / "generated_embeddings.json"
MODEL_DIR = BASE_DIR / "embedding_model"

print("=" * 55)
print("AGRICULTURAL EMBEDDING GENERATION")
print("=" * 55)

# Load prepared chunks
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

print("Chunks loaded:", len(chunks))

# Set model storage path to D: drive
ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR

# Load existing ONNX embedding model
print("\nLoading all-MiniLM-L6-v2...")
embedding_function = ONNXMiniLM_L6_V2()

# Generate embeddings in batches
batch_size = 32
results = []

for start in range(0, len(chunks), batch_size):
    batch = chunks[start:start + batch_size]
    texts = [item["text"] for item in batch]

    print(
        f"Generating embeddings: "
        f"{start + 1} to {start + len(batch)}"
    )

    vectors = embedding_function(texts)

    for item, vector in zip(batch, vectors):
        results.append({
            "id": item["id"],
            "text": item["text"],
            "metadata": item["metadata"],
            "embedding": vector.tolist()
        })

# Save generated vectors
with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False)

print("\n" + "=" * 55)
print("EMBEDDING GENERATION COMPLETED")
print("=" * 55)
print("Total embeddings:", len(results))
print("Embedding dimensions:", len(results[0]["embedding"]))
print("Output file:", OUTPUT_FILE)
print("SUCCESS!")
