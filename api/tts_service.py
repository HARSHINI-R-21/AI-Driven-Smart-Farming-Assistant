
import base64
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI


load_dotenv()


LANGUAGE_CODES = {
    "en": "en-IN",
    "ta": "ta-IN",
    "hi": "hi-IN",
    "kn": "kn-IN",
}


def synthesize_speech(text, language):
    """Convert an assistant answer into spoken audio."""

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        raise ValueError("Sarvam API key is not configured.")

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    if len(text) > 2500:
        raise ValueError("Text exceeds the 2500-character limit.")

    language_code = LANGUAGE_CODES.get(language)

    if not language_code:
        raise ValueError("Unsupported language.")

    client = SarvamAI(
        api_subscription_key=api_key
    )

    response = client.text_to_speech.convert(
        text=text,
        language_code=language_code,
        model="bulbul:v4-flash",
        speaker="simran_en_customer",
        output_audio_codec="wav",
    )

    audio_bytes = base64.b64decode(
        "".join(response.audios)
    )

    return audio_bytes
