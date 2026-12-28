
"""
Test multilingual question translation.
"""

from rag_pipeline.language_translator import (
    LanguageTranslator
)


def test_multilingual_translation():

    translator = LanguageTranslator()

    test_questions = {

        "en": "How can farmers control weeds in wheat cultivation?",

        "ta": "கோதுமை சாகுபடியில் களைகளை எவ்வாறு கட்டுப்படுத்தலாம்?",

        "hi": "गेहूं की खेती में खरपतवार को कैसे नियंत्रित करें?",

        "kn": "ಗೋಧಿ ಬೆಳೆಯಲ್ಲಿ ಕಳೆಗಳನ್ನು ಹೇಗೆ ನಿಯಂತ್ರಿಸಬಹುದು?"
    }

    print("\nMULTILINGUAL TRANSLATION TEST")
    print("=" * 55)

    for language, question in test_questions.items():

        print(f"\nLanguage: {language}")
        print("Original:", question)

        translated = translator.translate_to_english(
            question,
            language
        )

        print("English:", translated)

        assert translated
        assert isinstance(translated, str)

        if language == "en":
            assert translated == question

        print("PASS: Translation returned successfully.")

    print("\nALL TRANSLATION TESTS COMPLETED.")


if __name__ == "__main__":
    test_multilingual_translation()
