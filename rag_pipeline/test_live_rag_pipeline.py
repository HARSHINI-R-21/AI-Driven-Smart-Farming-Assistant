
"""
Live RAG Integration Test
Project: AI-Driven Smart Farming Assistant

Flow:
Farmer Question
    -> ChromaDB Retrieval
    -> RAG Context Builder
    -> Gemini Answer Generation
    -> Source Citations

Uses the existing vector database without modifying it.
"""

from pathlib import Path
import chromadb

from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

from rag_pipeline.context_builder import format_rag_context
from rag_pipeline.gemini_generator import GeminiGenerator


# --------------------------------------------------
# 1. Existing database configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_DIR = BASE_DIR / "vector_db"
MODEL_DIR = BASE_DIR / "embedding_model"

COLLECTION_NAME = "agricultural_knowledge"


def main():

    print("=" * 65)
    print("LIVE AGRICULTURAL RAG PIPELINE TEST")
    print("=" * 65)

    # --------------------------------------------------
    # 2. Connect to existing ChromaDB
    # --------------------------------------------------

    print("\nConnecting to existing ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    print("Collection:", collection.name)
    print("Available records:", collection.count())

    # --------------------------------------------------
    # 3. Load existing embedding model
    # --------------------------------------------------

    ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR
    embedding_function = ONNXMiniLM_L6_V2()

    # --------------------------------------------------
    # 4. Farmer's question
    # --------------------------------------------------

    question = (
        "How can farmers control weeds in wheat cultivation?"
    )

    print("\nFarmer's Question:")
    print(question)

    # --------------------------------------------------
    # 5. Retrieve relevant evidence from ChromaDB
    # --------------------------------------------------

    print("\nSearching ChromaDB...")

    query_embedding = embedding_function([question])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=5,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_ids = results["ids"][0]

    print("\nRetrieved chunks:", len(retrieved_ids))

    for index, chunk_id in enumerate(retrieved_ids):
        metadata = results["metadatas"][0][index]

        print(
            f"\n{index + 1}. {chunk_id}"
            f" | Crop: {metadata.get('crop')}"
            f" | Topic: {metadata.get('topic')}"
        )

    # --------------------------------------------------
    # 6. Prepare evidence using RAG context builder
    # --------------------------------------------------

    print("\nPreparing RAG context...")

    rag_context = format_rag_context(
        results,
        include_distance=True
    )

    print("Context chunks:", rag_context.chunk_count)
    print("Context characters:", rag_context.total_characters)
    print("Citations available:", len(rag_context.citations))

    if not rag_context.citations:
        print("\nNo relevant evidence found.")
        print("Gemini generation skipped.")
        return

    # --------------------------------------------------
    # 7. Generate answer using Gemini
    # --------------------------------------------------

    generator = None

    try:

        print("\nSending retrieved evidence to Gemini...")

        generator = GeminiGenerator()

        answer = generator.generate_answer(
            question=question,
            rag_context=rag_context
        )

        print("\n" + "=" * 65)
        print("GEMINI ANSWER USING LIVE CHROMADB EVIDENCE")
        print("=" * 65)

        print(answer)

        # --------------------------------------------------
        # 8. Basic validation
        # --------------------------------------------------

        print("\n" + "=" * 65)
        print("PIPELINE VALIDATION")
        print("=" * 65)

        if answer.strip():
            print("PASS: Gemini generated an answer.")

        if retrieved_ids:
            print("PASS: ChromaDB retrieved real evidence.")

        if any(
            citation.chunk_id in answer
            for citation in rag_context.citations
        ):
            print("PASS: Retrieved chunk citation is present.")
        else:
            print("WARNING: No retrieved chunk citation found.")

        print("\nLIVE RAG PIPELINE TEST COMPLETED.")

    except Exception as error:

        print("\nLIVE RAG PIPELINE TEST FAILED.")
        print("Error type:", type(error).__name__)
        print("Error message:", str(error))

    finally:

        if generator is not None:
            generator.close()


if __name__ == "__main__":
    main()
