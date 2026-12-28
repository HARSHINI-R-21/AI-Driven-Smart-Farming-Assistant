
"""
Multilingual RAG Integration Test

Tests:
1. English question retrieval.
2. Tamil question retrieval.
3. Hindi question retrieval.
4. Kannada question retrieval.

Uses existing ChromaDB evidence.
"""

from rag_pipeline.multilingual_rag_pipeline import (
    MultilingualRAGPipeline
)


TEST_QUESTIONS = {

    "en": (
        "How can farmers control weeds in wheat cultivation?"
    ),

    "ta": (
        "கோதுமை சாகுபடியில் களைகளை எவ்வாறு கட்டுப்படுத்தலாம்?"
    ),

    "hi": (
        "गेहूं की खेती में खरपतवार को कैसे नियंत्रित करें?"
    ),

    "kn": (
        "ಗೋಧಿ ಬೆಳೆಯಲ್ಲಿ ಕಳೆಗಳನ್ನು ಹೇಗೆ ನಿಯಂತ್ರಿಸಬಹುದು?"
    )
}


def test_multilingual_rag():

    print("=" * 65)
    print("MULTILINGUAL RAG INTEGRATION TEST")
    print("=" * 65)

    pipeline = MultilingualRAGPipeline()

    successful_tests = 0

    for language, question in TEST_QUESTIONS.items():

        print("\n" + "=" * 65)
        print("TESTING LANGUAGE:", language)
        print("=" * 65)

        output = pipeline.process_question(
            question=question,
            language=language
        )

        english_question = output["english_question"]
        results = output["retrieval_results"]
        rag_context = output["rag_context"]

        retrieved_ids = results["ids"][0]

        assert english_question.strip()
        assert len(retrieved_ids) > 0
        assert rag_context.chunk_count > 0
        assert len(rag_context.citations) > 0

        print("\nRetrieved source citations:")

        for citation in rag_context.citations:
            print("Chunk ID:", citation.chunk_id)

        print("\nPASS: Question processed.")
        print("PASS: English retrieval query generated.")
        print("PASS: ChromaDB retrieved agricultural evidence.")
        print("PASS: RAG citations prepared.")

        successful_tests += 1

    print("\n" + "=" * 65)
    print("FINAL MULTILINGUAL RAG TEST RESULTS")
    print("=" * 65)

    print("Successful language tests:", successful_tests)
    print("Total language tests:", len(TEST_QUESTIONS))

    assert successful_tests == 4

    print("\nALL MULTILINGUAL RAG TESTS PASSED.")


if __name__ == "__main__":
    test_multilingual_rag()
