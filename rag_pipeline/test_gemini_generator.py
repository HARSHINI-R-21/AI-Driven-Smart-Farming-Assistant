
"""
Test Script: Gemini RAG Answer Generation
Project: AI-Driven Smart Farming Assistant

Tests Gemini using sample agricultural evidence.
Does not modify the ChromaDB database.
"""

from rag_pipeline.context_builder import (
    RAGContext,
    Citation,
)
from rag_pipeline.gemini_generator import GeminiGenerator


def main():

    print("=" * 65)
    print("GEMINI RAG GENERATION TEST")
    print("=" * 65)

    # Step 1: Prepare sample agricultural evidence
    sample_citation = Citation(
        rank=1,
        chunk_id="WHEAT_TEST_001",
        crop="Wheat",
        topic="Weed Management",
        source="Sample Agricultural Advisory",
        source_pdf_page=5,
        section="Weed Control",
    )

    sample_context = RAGContext(
        context_text="""
[EVIDENCE CHUNK 1 | ID: WHEAT_TEST_001]
Crop: Wheat
Topic: Weed Management
Source: Sample Agricultural Advisory
PDF Page: 5

Content:
Farmers should monitor wheat fields regularly for weed growth.
Timely weed management helps reduce competition between weeds
and wheat plants for nutrients, water and sunlight.

[END CHUNK 1 | ID: WHEAT_TEST_001]
""",
        citations=[sample_citation],
        chunk_count=1,
        total_characters=300,
        is_truncated=False,
    )

    # Step 2: Define the farmer's question
    question = (
        "Why is timely weed management important "
        "in wheat cultivation?"
    )

    print("\nFarmer Question:")
    print(question)

    # Step 3: Generate answer using Gemini
    generator = None

    try:
        generator = GeminiGenerator()

        print("\nSending evidence to Gemini...")
        answer = generator.generate_answer(
            question=question,
            rag_context=sample_context,
        )

        print("\n" + "=" * 65)
        print("GEMINI GENERATED ANSWER")
        print("=" * 65)
        print(answer)

        # Step 4: Basic citation verification
        print("\n" + "=" * 65)
        print("TEST VALIDATION")
        print("=" * 65)

        if "WHEAT_TEST_001" in answer:
            print("PASS: Source citation is included.")
        else:
            print("WARNING: Source citation is missing.")

        if answer.strip():
            print("PASS: Gemini generated a non-empty answer.")

        print("\nGEMINI RAG TEST COMPLETED.")

    except Exception as error:
        print("\nGEMINI RAG TEST FAILED.")
        print("Error type:", type(error).__name__)
        print("Error message:", str(error))

    finally:
        if generator is not None:
            generator.close()


if __name__ == "__main__":
    main()
