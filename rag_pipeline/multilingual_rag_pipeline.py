
"""
Multilingual RAG Pipeline
Project: AI-Driven Smart Farming Assistant

Workflow:
Farmer Question
    -> Language Translation
    -> ChromaDB Semantic Retrieval
    -> RAG Context Preparation

Uses the existing persistent vector database.
Does not modify existing records.
"""

import os
from pathlib import Path
import chromadb

from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import (
    ONNXMiniLM_L6_V2
)

from rag_pipeline.language_translator import LanguageTranslator
from rag_pipeline.context_builder import format_rag_context
from typing import Any, cast

# --------------------------------------------------
# 1. Existing database configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_DIR = Path(os.getenv("CHROMA_DB_PATH", str(BASE_DIR / "vector_db")))
MODEL_DIR = Path(os.getenv("ONNX_MODEL_PATH", str(BASE_DIR / "embedding_model")))

COLLECTION_NAME = "agricultural_knowledge"

TOP_K = 5

# --------------------------------------------------
# Crop detection configuration
# --------------------------------------------------

SUPPORTED_CROPS = ["Tomato", "Potato", "Wheat"]


def detect_crop(question: str) -> str | None:
    """
    Detect a supported crop from the English question.
    Returns the crop name or None if no crop is identified.
    """

    normalized_question = question.lower()

    for crop in SUPPORTED_CROPS:
        if crop.lower() in normalized_question:
            return crop

    return None

class MultilingualRAGPipeline:

    def __init__(self):

        print("Initializing multilingual RAG pipeline...")

        # Initialize translator
        self.translator = LanguageTranslator()

        # Connect to existing ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(DB_DIR)
        )

        self.collection = self.client.get_collection(
            name=COLLECTION_NAME
        )

        # Load existing embedding model
        ONNXMiniLM_L6_V2.DOWNLOAD_PATH = MODEL_DIR

        self.embedding_function = ONNXMiniLM_L6_V2()

        print("ChromaDB connected successfully.")
        print("Available records:", self.collection.count())

    def process_question(self, question, language):

        """
        Translate the question and retrieve
        relevant agricultural evidence.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        print("\nOriginal farmer question:")
        print(question)

        # ------------------------------------------
        # 2. Translate into English
        # ------------------------------------------

        english_question = self.translator.translate_to_english(
            question=question,
            source_language=language
        )

        print("\nEnglish retrieval question:")
        print(english_question)

        # ------------------------------------------
        # 3. Detect crop from English question
        # ------------------------------------------
        detected_crop = detect_crop(english_question)
        print("\nDetected crop:", detected_crop if detected_crop else "No crop detected")

        # ------------------------------------------
        # 3. Generate query embedding
        # ------------------------------------------

        query_embedding = self.embedding_function(
            [english_question]
        )

        # ------------------------------------------
        # 5. Retrieve evidence using crop filtering
        # ------------------------------------------
        if detected_crop:
            print(f"\nApplying crop filter: {detected_crop}")
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=min(
                    TOP_K,
                    self.collection.count()
                ),
                where={"crop": detected_crop},
                include=[
                    "documents",
                    "metadatas",
                    "distances"
                ]
            )
        else:
            print("\nNo crop detected. Using general retrieval.")
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=min(
                    TOP_K,
                    self.collection.count()
                ),
                include=[
                    "documents",
                    "metadatas",
                    "distances"
                ]
            )
        retrieved_ids = (
            results["ids"][0]
            if results["ids"]
            else []
        )

        print("\nRetrieved chunks:", len(retrieved_ids))

        for index, chunk_id in enumerate(retrieved_ids):

            # pyrefly: ignore[unsupported-operation]
            metadata = results["metadatas"][0][index]

            print(
                f"\n{index + 1}. {chunk_id}"
                f" | Crop: {metadata.get('crop')}"
                f" | Topic: {metadata.get('topic')}"
            )

        # ------------------------------------------
        # 5. Prepare RAG context
        # ------------------------------------------

        rag_context = format_rag_context(
    cast(dict[str, Any], results),
    include_distance=True
)

        print("\nRAG context prepared.")
        print("Context chunks:", rag_context.chunk_count)
        print("Context characters:", rag_context.total_characters)
        print("Available citations:", len(rag_context.citations))

        return {
            "original_question": question,
            "language": language,
            "english_question": english_question,
            "retrieval_results": results,
            "rag_context": rag_context
        }
