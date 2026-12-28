
import json
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "generated_embeddings.json"
DB_DIR = BASE_DIR / "vector_db"

COLLECTION_NAME = "agricultural_knowledge"

print("=" * 55)
print("CHROMADB STORAGE")
print("=" * 55)

# Load generated embeddings
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

print("Records loaded:", len(records))

# Create persistent ChromaDB client
client = chromadb.PersistentClient(path=str(DB_DIR))

# Create or retrieve collection
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

# Store records in batches
batch_size = 50

for start in range(0, len(records), batch_size):
    batch = records[start:start + batch_size]

    collection.upsert(
        ids=[item["id"] for item in batch],
        embeddings=[item["embedding"] for item in batch],
        documents=[item["text"] for item in batch],
        metadatas=[item["metadata"] for item in batch]
    )

    print(
        f"Stored records: "
        f"{start + 1} to {start + len(batch)}"
    )

# Verify stored records
print("\n" + "=" * 55)
print("STORAGE VERIFICATION")
print("=" * 55)

print("Collection:", collection.name)
print("Total stored records:", collection.count())
print("Database location:", DB_DIR)

if collection.count() == len(records):
    print("\nSUCCESS: All embeddings stored in ChromaDB!")
else:
    print("\nWARNING: Stored record count does not match input.")
