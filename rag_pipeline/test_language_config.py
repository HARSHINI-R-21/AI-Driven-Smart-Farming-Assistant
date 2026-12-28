
from rag_pipeline.language_config import (
    get_supported_languages,
    get_language_instruction,
    is_supported_language
)


def test_language_configuration():

    languages = get_supported_languages()

    print("\nSUPPORTED LANGUAGES")
    print("===================")

    for code, details in languages.items():
        print(
            code,
            "-",
            details["name"],
            "-",
            details["native_name"]
        )

    assert len(languages) == 4

    assert is_supported_language("en")
    assert is_supported_language("ta")
    assert is_supported_language("hi")
    assert is_supported_language("kn")

    assert not is_supported_language("fr")

    for code in languages:
        instruction = get_language_instruction(code)
        assert instruction

    print("\nPASS: All four languages configured.")
    print("PASS: Language validation successful.")
    print("LANGUAGE CONFIGURATION TEST COMPLETED.")


if __name__ == "__main__":
    test_language_configuration()
