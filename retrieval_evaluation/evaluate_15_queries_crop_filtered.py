
from pathlib import Path
import csv
import chromadb

from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_DIR = BASE_DIR / "vector_db"
MODEL_DIR = BASE_DIR / "embedding_model"

RESULTS_DIR = Path(__file__).resolve().parent / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

COLLECTION_NAME = "agricultural_knowledge"

# Separate files: original baseline results remain untouched
OUTPUT_FILE = RESULTS_DIR / "retrieval_results_crop_filtered.csv"
EVALUATION_FILE = RESULTS_DIR / "manual_evaluation_crop_filtered.csv"

# --------------------------------------------------
# 2. FIFTEEN EVALUATION QUERIES
# --------------------------------------------------

queries = [
    ("Q01", "Tomato", "What are the common diseases affecting tomato plants?"),
    ("Q02", "Tomato", "How can farmers control pests in tomato cultivation?"),
    ("Q03", "Tomato", "What irrigation practices are recommended for tomato crops?"),
    ("Q04", "Tomato", "What nutrient management practices are suitable for tomato cultivation?"),
    ("Q05", "Tomato", "What are the recommended harvesting practices for tomatoes?"),

    ("Q06", "Potato", "What soil conditions are suitable for potato cultivation?"),
    ("Q07", "Potato", "How can farmers manage late blight in potato crops?"),
    ("Q08", "Potato", "What fertilizer management practices are recommended for potatoes?"),
    ("Q09", "Potato", "How can weeds be controlled in potato fields?"),
    ("Q10", "Potato", "What are the recommended harvesting and storage practices for potatoes?"),

    ("Q11", "Wheat", "What climatic conditions are suitable for wheat cultivation?"),
    ("Q12", "Wheat", "How can farmers control weeds in wheat cultivation?"),
    ("Q13", "Wheat", "What are the common diseases affecting wheat crops?"),
    ("Q14", "Wheat", "How should irrigation be managed during wheat cultivation?"),
    ("Q15", "Wheat", "What nutrient management practices improve wheat growth?")
]

# --------------------------------------------------
# 3. CONNECT TO EXISTING VECTOR DATABASE
# --------------------------------------------------

print("=" * 65)
print("CROP-FILTERED AGRICULTURAL RETRIEVAL EVALUATION")
print("=" * 65)

client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_collection(name=COLLECTION_NAME)

print("Collection:", collection.name)
print("Total stored chunks:", collection.count())

# --------------------------------------------------
# 4. LOAD EXISTING EMBEDDING MODEL
# --------------------------------------------------

ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR
embedding_function = ONNXMiniLM_L6_V2()

print("Embedding model loaded successfully.")

# --------------------------------------------------
# 5. EXECUTE CROP-FILTERED QUERIES
# --------------------------------------------------

retrieval_rows = []
evaluation_rows = []

for query_id, crop, question in queries:

    print("\n" + "-" * 65)
    print(f"{query_id} | Expected Crop: {crop}")
    print("Query:", question)

    query_embedding = embedding_function([question])

    # Retrieve only chunks belonging to the expected crop
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=5,
        where={"crop": crop},
        include=["documents", "metadatas", "distances"]
    )

    result_count = len(results["ids"][0])

    print("Retrieved results:", result_count)

    for i in range(result_count):

        metadata = results["metadatas"][0][i] or {}
        document = results["documents"][0][i] or ""

        row = {
            "Query ID": query_id,
            "Expected Crop": crop,
            "Query": question,
            "Rank": i + 1,
            "Chunk ID": results["ids"][0][i],
            "Retrieved Crop": metadata.get("crop", ""),
            "Topic": metadata.get("topic", ""),
            "Source": metadata.get("source", ""),
            "Source PDF Page": metadata.get("source_pdf_page", ""),
            "Cosine Distance": results["distances"][0][i],
            "Retrieved Text": document
        }

        retrieval_rows.append(row)

        print(f"\nRank {i + 1}")
        print("Chunk ID:", row["Chunk ID"])
        print("Retrieved Crop:", row["Retrieved Crop"])
        print("Topic:", row["Topic"])
        print("Source Page:", row["Source PDF Page"])
        print("Cosine Distance:", row["Cosine Distance"])
        print("Text:", document[:250])

    evaluation_rows.append({
        "Query ID": query_id,
        "Expected Crop": crop,
        "Query": question,
        "Manual Evaluation": "",
        "Remarks": "",
        "Dataset Coverage": ""
    })

# --------------------------------------------------
# 6. EXPORT CROP-FILTERED RESULTS
# --------------------------------------------------

retrieval_fields = [
    "Query ID",
    "Expected Crop",
    "Query",
    "Rank",
    "Chunk ID",
    "Retrieved Crop",
    "Topic",
    "Source",
    "Source PDF Page",
    "Cosine Distance",
    "Retrieved Text"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=retrieval_fields)
    writer.writeheader()
    writer.writerows(retrieval_rows)

# --------------------------------------------------
# 7. CREATE SEPARATE MANUAL EVALUATION TEMPLATE
# --------------------------------------------------

evaluation_fields = [
    "Query ID",
    "Expected Crop",
    "Query",
    "Manual Evaluation",
    "Remarks",
    "Dataset Coverage"
]

with open(EVALUATION_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=evaluation_fields)
    writer.writeheader()
    writer.writerows(evaluation_rows)

# --------------------------------------------------
# 8. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("CROP-FILTERED EVALUATION COMPLETED")
print("=" * 65)

print("Total queries executed:", len(queries))
print("Total retrieved results:", len(retrieval_rows))
print("Expected maximum results:", len(queries) * 5)

print("\nResults saved to:")
print(OUTPUT_FILE)

print("\nManual evaluation template saved to:")
print(EVALUATION_FILE)

print("\nSUCCESS: All queries used crop metadata filtering.")
