
from pathlib import Path
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

# Store the embedding model on D: drive
MODEL_DIR = Path(__file__).resolve().parent / "embedding_model"

# Override ChromaDB's default C: drive cache location
ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR

print("Loading embedding model...")
print("Model:", ONNXMiniLM_L6_V2.MODEL_NAME)
print("Model storage:", MODEL_DIR)

# Initialize the embedding model
embedding_function = ONNXMiniLM_L6_V2()

# Generate a test embedding
sample_text = [
    "Rice requires proper water management and nutrient management."
]

embeddings = embedding_function(sample_text)

print("\nSUCCESS: Embedding model loaded!")
print("Number of embeddings:", len(embeddings))
print("Embedding dimensions:", len(embeddings[0]))
print("Model location:", MODEL_DIR)
