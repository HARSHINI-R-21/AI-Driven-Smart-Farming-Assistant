
from pathlib import Path
import chromadb

from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "vector_db"
MODEL_DIR = BASE_DIR / "embedding_model"

COLLECTION_NAME = "agricultural_knowledge"

print("=" * 55)
print("AGRICULTURAL SEMANTIC SEARCH TEST")
print("=" * 55)

# Connect to existing persistent database
client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_collection(
    name=COLLECTION_NAME
)

print("Collection:", collection.name)
print("Available records:", collection.count())

# Load the existing embedding model
ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR
embedding_function = ONNXMiniLM_L6_V2()

# Farmer's question
query = "How can farmers control weeds in wheat cultivation?"
print("\nFarmer's question:", query)
print("\nGenerating query embedding...")

query_embedding = embedding_function([query])

# Search for the five most similar chunks
results = collection.query(
    query_embeddings=query_embedding,
    n_results=5,
    include=["documents", "metadatas", "distances"]
)

print("\n" + "=" * 55)
print("TOP 5 SEARCH RESULTS")
print("=" * 55)

for i in range(len(results["ids"][0])):
    metadata = results["metadatas"][0][i]

    print(f"\nResult {i + 1}")
    print("-" * 40)
    print("Chunk ID:", results["ids"][0][i])
    print("Crop:", metadata.get("crop"))
    print("Topic:", metadata.get("topic"))
    print("Source:", metadata.get("source"))
    print("Source PDF page:", metadata.get("source_pdf_page"))
    print("Cosine distance:", results["distances"][0][i])
    print("Retrieved text:")
    print(results["documents"][0][i][:500])

print("\n" + "=" * 55)
print("SUCCESS: Semantic search completed!")
print("=" * 55)
