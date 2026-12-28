
"""
Multilingual Configuration
Project: AI-Driven Smart Farming Assistant

Supported languages:
English, Tamil, Hindi and Kannada.
"""

SUPPORTED_LANGUAGES = {
    "en": {
        "name": "English",
        "native_name": "English",
        "instruction": (
            "Respond entirely in natural, simple and grammatically "
            "correct English. Use clear agricultural terminology."
        )
    },

    "ta": {
        "name": "Tamil",
        "native_name": "தமிழ்",
        "instruction": (
            "தமிழில் இயல்பான, எளிய மற்றும் தெளிவான மொழியில் பதிலளிக்கவும். "
            "முழுப் பதிலையும் தமிழில் எழுதவும். தேவையற்ற ஆங்கிலம் அல்லது "
            "பிற மொழிச் சொற்களைப் பயன்படுத்த வேண்டாம். வேளாண் தொழில்நுட்பச் "
            "சொற்களுக்கு இயன்றவரை பொருத்தமான தமிழ்ச் சொற்களைப் பயன்படுத்தவும். "
            "அறிவியல் பெயர்கள், எண்கள் மற்றும் அளவீட்டு அலகுகளைத் துல்லியமாக "
            "வைத்திருக்கவும்."
        )
    },

    "hi": {
        "name": "Hindi",
        "native_name": "हिन्दी",
        "instruction": (
            "उत्तर सरल, स्वाभाविक और व्याकरण की दृष्टि से सही हिन्दी में दें। "
            "पूरा उत्तर हिन्दी में लिखें। अनावश्यक अंग्रेज़ी या किसी अन्य "
            "भाषा के शब्दों का प्रयोग न करें। कृषि संबंधी तकनीकी शब्दों के "
            "लिए जहाँ संभव हो, उपयुक्त हिन्दी शब्दों का उपयोग करें। "
            "वैज्ञानिक नाम, संख्याएँ और मापन की इकाइयाँ सही रखें।"
        )
    },

    "kn": {
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "instruction": (
    "ಸರಳ, ಸಹಜ, ಸ್ಪಷ್ಟ ಮತ್ತು ವ್ಯಾಕರಣಬದ್ಧ ಕನ್ನಡದಲ್ಲಿ ಉತ್ತರಿಸಿ. "
    "ಸಂಪೂರ್ಣ ಉತ್ತರವನ್ನು ಕನ್ನಡದಲ್ಲಿಯೇ ಬರೆಯಿರಿ. ಅನಗತ್ಯ ಇಂಗ್ಲಿಷ್ "
    "ಅಥವಾ ಇತರ ಭಾಷೆಗಳ ಪದಗಳನ್ನು ಬಳಸಬೇಡಿ. ಕೃಷಿ ತಾಂತ್ರಿಕ ಪದಗಳಿಗೆ "
    "ಸಾಧ್ಯವಾದಷ್ಟು ಸೂಕ್ತವಾದ ಕನ್ನಡ ಪದಗಳನ್ನು ಬಳಸಿ. "
    "ಪ್ರತಿಯೊಂದು ಕನ್ನಡ ಪದದ ಕಾಗುಣಿತ ಮತ್ತು ವ್ಯಾಕರಣವನ್ನು ಸರಿಯಾಗಿ ಪರಿಶೀಲಿಸಿ. "
    "ಅಪೂರ್ಣ ಅಥವಾ ತಪ್ಪಾದ ಪದಗಳನ್ನು ಬಳಸಬೇಡಿ. "
    "ಉತ್ತರವನ್ನು ನೀಡುವ ಮೊದಲು ಭಾಷೆಯ ಸರಿಯಾದ ಬಳಕೆಯನ್ನು ಪರಿಶೀಲಿಸಿ. "
    "ವೈಜ್ಞಾನಿಕ ಹೆಸರುಗಳು, ಸಂಖ್ಯೆಗಳು ಮತ್ತು ಅಳತೆಯ ಘಟಕಗಳನ್ನು ನಿಖರವಾಗಿ ಉಳಿಸಿಕೊಳ್ಳಿ."
)
    }
}


def get_supported_languages():
    """Return all supported languages."""
    return SUPPORTED_LANGUAGES


def get_language_instruction(language_code):
    """Return the instruction for the selected language."""

    language = SUPPORTED_LANGUAGES.get(language_code)

    if language is None:
        raise ValueError(
            f"Unsupported language code: {language_code}"
        )

    return language["instruction"]


def is_supported_language(language_code):
    """Check whether a language is supported."""

    return language_code in SUPPORTED_LANGUAGES

def detect_question_language(
    question,
    fallback_language="en",
    language_hint=None,
):
    """
    Detect the language of a question using Unicode scripts.

    Native scripts take priority. For Latin-script text,
    use a valid voice language hint or default to English.
    """

    if not isinstance(question, str) or not question.strip():
        return (
            language_hint
            if is_supported_language(language_hint)
            else fallback_language
        )

    script_counts = {
        "ta": 0,
        "hi": 0,
        "kn": 0,
        "en": 0,
    }

    for char in question:
        code = ord(char)

        if 0x0B80 <= code <= 0x0BFF:
            script_counts["ta"] += 1
        elif 0x0900 <= code <= 0x097F:
            script_counts["hi"] += 1
        elif 0x0C80 <= code <= 0x0CFF:
            script_counts["kn"] += 1
        elif (
            0x0041 <= code <= 0x005A
            or 0x0061 <= code <= 0x007A
        ):
            script_counts["en"] += 1

    native_counts = {
        code: count
        for code, count in script_counts.items()
        if code != "en" and count > 0
    }

    if native_counts:
        highest_count = max(native_counts.values())
        winners = [
            code
            for code, count in native_counts.items()
            if count == highest_count
        ]

        if len(winners) == 1:
            return winners[0]

        if is_supported_language(language_hint):
            return language_hint

        return fallback_language

    if script_counts["en"] > 0:
        if is_supported_language(language_hint):
            return language_hint
        return "en"

    if is_supported_language(language_hint):
        return language_hint

    return fallback_language