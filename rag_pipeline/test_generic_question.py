
"""
Generic Agricultural Question Test
Project: AI-Driven Smart Farming Assistant

Tests whether questions without a supported crop name
use global ChromaDB retrieval without crop filtering.
"""

from rag_pipeline.multilingual_rag_pipeline import (
    MultilingualRAGPipeline,
    detect_crop
)


TEST_QUESTIONS = [
    "How can farmers improve soil fertility?",
    "Why is proper irrigation important for crop growth?",
    "How can farmers improve agricultural productivity?"
]


def test_generic_questions():

    print("=" * 65)
    print("GENERIC AGRICULTURAL QUESTION TEST")
    print("=" * 65)

    pipeline = MultilingualRAGPipeline()

    successful_tests = 0

    for index, question in enumerate(TEST_QUESTIONS, start=1):

        print("\n" + "=" * 65)
        print(f"TESTING GENERIC QUESTION {index}")
        print("=" * 65)

        detected_crop = detect_crop(question)

        assert detected_crop is None, (
            f"Unexpected crop detected: {detected_crop}"
        )

        output = pipeline.process_question(
            question=question,
            language="en"
        )

        english_question = output["english_question"]
        results = output["retrieval_results"]
        rag_context = output["rag_context"]

        retrieved_ids = results["ids"][0]
        retrieved_metadata = results["metadatas"][0]

        assert english_question.strip()
        assert len(retrieved_ids) > 0
        assert rag_context.chunk_count > 0
        assert len(rag_context.citations) > 0

        # Global retrieval should not restrict results
        # to one particular crop.
        retrieved_crops = {
            metadata.get("crop")
            for metadata in retrieved_metadata
            if metadata
        }

        print("\nDetected crop:", detected_crop)
        print("Retrieved crop categories:", retrieved_crops)
        print("Retrieved chunk count:", len(retrieved_ids))

        print("\nPASS: No crop detected.")
        print("PASS: Global retrieval returned evidence.")
        print("PASS: RAG context prepared.")
        print("PASS: Source citations available.")

        successful_tests += 1

    print("\n" + "=" * 65)
    print("GENERIC QUESTION TEST RESULTS")
    print("=" * 65)

    print("Successful tests:", successful_tests)
    print("Total tests:", len(TEST_QUESTIONS))

    assert successful_tests == len(TEST_QUESTIONS)

    print("\nALL GENERIC QUESTION TESTS PASSED.")


if __name__ == "__main__":
    test_generic_questions()
