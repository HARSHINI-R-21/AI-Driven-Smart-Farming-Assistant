
from typing import Any, Dict
from uuid import uuid4
from rag_pipeline.multilingual_rag_pipeline import (
    MultilingualRAGPipeline,
    detect_crop,
)

from rag_pipeline.gemini_generator import GeminiGenerator

from rag_pipeline.language_config import (
    get_supported_languages,
    is_supported_language,
    detect_question_language,
)

class RAGService:
    """Connects multilingual RAG retrieval with Gemini generation."""

    def __init__(self):
        print("Initializing Smart Farming RAG service...")

        self.rag_pipeline = MultilingualRAGPipeline()
        self.generator = GeminiGenerator()

        print("Smart Farming RAG service initialized.")

    def get_languages(self) -> Dict[str, Any]:
        return get_supported_languages()

    def ask_question(
        self,
        question: str,
        language: str = "en",
        language_hint: str = None,
    ) -> Dict[str, Any]:

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not is_supported_language(language):
            raise ValueError(
                f"Unsupported language code: {language}"
            )

        detected_language = detect_question_language(
            question=question,
            fallback_language=language,
            language_hint=language_hint,
        )

        rag_result = self.rag_pipeline.process_question(
            question=question,
            language=detected_language,
        )

        rag_context = rag_result["rag_context"]

        answer = self.generator.generate_answer(
            question=question,
            rag_context=rag_context,
            language=detected_language,
        )

        citations = [
            {
                "rank": citation.rank,
                "chunk_id": citation.chunk_id,
                "crop": citation.crop,
                "topic": citation.topic,
                "source": citation.source,
                "source_pdf_page": str(
                    citation.source_pdf_page
                ),
                "section": citation.section,
            }
            for citation in rag_context.citations
        ]

        review_reasons = []


        if rag_context.chunk_count <= 0:
            review_reasons.append(
                "No agricultural knowledge chunks were retrieved."
            )

        if not citations:
            review_reasons.append(
                "No source citations were available."
            )

        response_id = str(uuid4())

        review_status = (
            "needs_review"
            if review_reasons
            else "no_review_needed"
        )

        return {
            "success": True,
            "response_id": response_id,
            "question": question,
            "language": detected_language,
            "language_name": get_supported_languages()[
                detected_language
            ]["name"],
            "detected_crop": detect_crop(
                rag_result["english_question"]
            ),
            "answer": answer,
            "citations": citations,
            "retrieved_chunks": rag_context.chunk_count,
            "review_status": review_status,
            "review_reasons": review_reasons,
        }

    def close(self):
        """Close external API clients."""

        self.generator.close()
        self.rag_pipeline.translator.client.close()
        self.rag_pipeline.client.close()
