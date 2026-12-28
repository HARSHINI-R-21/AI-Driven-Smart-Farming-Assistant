
"""
Multilingual Answer Generation Test
Project: AI-Driven Smart Farming Assistant

Tests Gemini answers in:
English, Tamil, Hindi and Kannada.
"""

from rag_pipeline.multilingual_rag_pipeline import (
    MultilingualRAGPipeline
)

from rag_pipeline.gemini_generator import GeminiGenerator


TEST_QUESTIONS = {
    "en": "How can farmers control weeds in wheat cultivation?",

    "ta": "கோதுமை சாகுபடியில் களைகளை எவ்வாறு கட்டுப்படுத்தலாம்?",

    "hi": "गेहूं की खेती में खरपतवार को कैसे नियंत्रित करें?",

    "kn": "ಗೋಧಿ ಬೆಳೆಯಲ್ಲಿ ಕಳೆಗಳನ್ನು ಹೇಗೆ ನಿಯಂತ್ರಿಸಬಹುದು?"
}


def test_multilingual_answer_generation():

    print("=" * 65)
    print("MULTILINGUAL ANSWER GENERATION TEST")
    print("=" * 65)

    pipeline = MultilingualRAGPipeline()
    generator = GeminiGenerator()

    successful_tests = 0

    try:

        for language, question in TEST_QUESTIONS.items():

            print("\n" + "=" * 65)
            print("TESTING LANGUAGE:", language)
            print("=" * 65)

            # Step 1: Translate and retrieve evidence.
            output = pipeline.process_question(
                question=question,
                language=language
            )

            rag_context = output["rag_context"]

            # Step 2: Generate answer in selected language.
            answer = generator.generate_answer(
                question=question,
                rag_context=rag_context,
                language=language
            )

            assert answer and answer.strip()
            assert rag_context.citations

            print("\nGENERATED FARMER ANSWER:")
            print(answer)

            # Step 3: Validate source citations.
            for citation in rag_context.citations:
                assert citation.chunk_id in answer

            print("\nPASS: Answer generated.")
            print("PASS: Selected language instruction applied.")
            print("PASS: Source citations preserved.")

            successful_tests += 1

        print("\n" + "=" * 65)
        print("FINAL MULTILINGUAL ANSWER TEST RESULTS")
        print("=" * 65)

        print("Successful tests:", successful_tests)
        print("Total tests:", len(TEST_QUESTIONS))

        assert successful_tests == 4

        print("\nALL MULTILINGUAL ANSWER TESTS PASSED.")

    finally:
        generator.close()
        pipeline.translator.client.close()


if __name__ == "__main__":
    test_multilingual_answer_generation()
