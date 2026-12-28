"""
Test Script for RAG Context Preparation Function
Project: AI-Driven Smart Farming Assistant with Multilingual Guidance

This test script validates the `format_rag_context` function:
1. Real ChromaDB Retrieval Test:
   - Question: "How can farmers control weeds in wheat cultivation?"
   - Queries existing `agricultural_knowledge` collection (189 records) via ONNX MiniLM.
   - Formats retrieved chunks and displays question, chunk count, context, and source traceability.
2. Edge Case Tests:
   - Empty retrieval results (None, empty dict, empty nested arrays).
   - Missing optional metadata (missing crop, topic, source, or page).
   - Context budget limiting (chunk limiting via max_chunks and character limiting via max_chars).
3. Database Integrity Verification:
   - Confirms ChromaDB record count remains exactly 189.
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import chromadb
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2

from rag_pipeline.context_builder import (
    format_rag_context,
    build_rag_prompt,
    format_citations_markdown
)

DB_DIR = BASE_DIR / "vector_db"
MODEL_DIR = BASE_DIR / "embedding_model"
COLLECTION_NAME = "agricultural_knowledge"


def run_tests():
    print("=" * 80)
    print("RAG CONTEXT BUILDER VALIDATION SUITE")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # TEST 1: REAL CHROMADB RETRIEVAL TEST
    # -------------------------------------------------------------------------
    print("\n[TEST 1] ACTUAL CHROMADB RETRIEVAL TEST")
    print("-" * 80)

    # 1. Connect to persistent database
    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.get_collection(name=COLLECTION_NAME)
    initial_count = collection.count()
    print(f"Connected to collection '{COLLECTION_NAME}' (Total records: {initial_count})")

    # 2. Load ONNX embedding function
    ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR
    embedding_function = ONNXMiniLM_L6_V2()

    # 3. Farmer question
    farmer_question = "How can farmers control weeds in wheat cultivation?"
    print(f"Farmer Question: '{farmer_question}'")

    # 4. Query ChromaDB for top 5 chunks
    query_vector = embedding_function([farmer_question])
    raw_results = collection.query(
        query_embeddings=query_vector,
        n_results=5,
        include=["documents", "metadatas", "distances"]
    )

    retrieved_count = len(raw_results["ids"][0])
    print(f"Raw Retrieved Chunks: {retrieved_count}")

    # 5. Format context
    # pyrefly: ignore[bad-argument-type]
    rag_context = format_rag_context(raw_results, include_distance=True)

    print("\n--- PREPARED CONTEXT OUTPUT ---")
    print(rag_context.context_text)

    print("\n--- CHUNK IDS & SOURCE TRACEABILITY ---")
    print(format_citations_markdown(rag_context.citations))
    print(f"\nMetadata Summary: Chunks included: {rag_context.chunk_count} | Characters: {rag_context.total_characters} | Truncated: {rag_context.is_truncated}")

    # 6. Test RAG Prompt Generation
    print("\n--- FULL GROUNDED RAG PROMPT PREVIEW ---")
    full_prompt = build_rag_prompt(farmer_question, rag_context)
    print(full_prompt[:650] + "\n... [Truncated prompt preview for display]")

    # -------------------------------------------------------------------------
    # TEST 2: EMPTY RETRIEVAL RESULTS
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("[TEST 2] EMPTY RETRIEVAL RESULTS HANDLING")
    print("-" * 80)

    # Test with None
    res_none = format_rag_context(None)
    print(f"Test 2A (Input = None):")
    print(f"  Context Text: '{res_none.context_text}'")
    print(f"  Chunk Count: {res_none.chunk_count} | Citations: {len(res_none.citations)}")
    assert res_none.chunk_count == 0, "Chunk count should be 0 for None input"

    # Test with empty nested lists
    empty_chroma_dict = {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    res_empty_dict = format_rag_context(empty_chroma_dict)
    print(f"\nTest 2B (Input = empty ChromaDB dict):")
    print(f"  Context Text: '{res_empty_dict.context_text}'")
    print(f"  Chunk Count: {res_empty_dict.chunk_count}")
    assert res_empty_dict.chunk_count == 0, "Chunk count should be 0 for empty dict input"

    # -------------------------------------------------------------------------
    # TEST 3: MISSING OPTIONAL METADATA
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("[TEST 3] MISSING OPTIONAL METADATA SAFE FALLBACKS")
    print("-" * 80)

    synthetic_missing_meta = {
        "ids": [["ANON_001", "ANON_002"]],
        "documents": [["Ensure proper nitrogen application at crown root stage.", "Apply herbicide before weed emergence."]],
        "metadatas": [[
            {},  # completely empty metadata
            {"crop": "Wheat", "topic": None, "source": None, "source_pdf_page": 0}  # partial / None values
        ]]
    }

    res_missing = format_rag_context(synthetic_missing_meta)
    print(res_missing.context_text)
    print("\nCitations extracted with safe fallbacks:")
    for c in res_missing.citations:
        print(" ", c.to_citation_line())
    assert res_missing.chunk_count == 2, "Should safely format all chunks with missing metadata"

    # -------------------------------------------------------------------------
    # TEST 4: CONTEXT BUDGET & LENGTH LIMITING
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("[TEST 4] CONTEXT LIMITING (MAX_CHUNKS & MAX_CHARS)")
    print("-" * 80)

    # 4A. Limit by max_chunks = 2
    # pyrefly: ignore[bad-argument-type]
    res_limited_chunks = format_rag_context(raw_results, max_chunks=2)
    print(f"Test 4A (max_chunks = 2):")
    print(f"  Included Chunks: {res_limited_chunks.chunk_count} (IDs: {res_limited_chunks.get_chunk_ids()})")
    print(f"  Total Characters: {res_limited_chunks.total_characters}")
    print(f"  Is Truncated: {res_limited_chunks.is_truncated}")
    assert res_limited_chunks.chunk_count == 2, "Expected exactly 2 chunks"
    assert res_limited_chunks.is_truncated is True, "Expected is_truncated=True"

    # 4B. Limit by max_chars = 600
    # pyrefly: ignore[bad-argument-type]
    res_limited_chars = format_rag_context(raw_results, max_chars=600)
    print(f"\nTest 4B (max_chars = 600):")
    print(f"  Included Chunks: {res_limited_chars.chunk_count} (IDs: {res_limited_chars.get_chunk_ids()})")
    print(f"  Total Characters: {res_limited_chars.total_characters} (Budget: 600)")
    print(f"  Is Truncated: {res_limited_chars.is_truncated}")
    assert res_limited_chars.total_characters <= 600, "Character count must not exceed max_chars"

    # -------------------------------------------------------------------------
    # TEST 5: DATABASE INTEGRITY VERIFICATION
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("[TEST 5] DATABASE INTEGRITY VERIFICATION")
    print("-" * 80)
    final_count = collection.count()
    print(f"Initial Record Count: {initial_count}")
    print(f"Final Record Count:   {final_count}")
    assert initial_count == final_count == 189, f"Expected 189 records, found {final_count}!"
    print("SUCCESS: Existing ChromaDB vector database was not modified or overwritten.")
    print("=" * 80)
    print("ALL TESTS PASSED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    run_tests()
