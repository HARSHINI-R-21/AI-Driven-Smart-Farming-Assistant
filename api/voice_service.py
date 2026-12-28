
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI


load_dotenv()


def transcribe_audio(audio_file):
    """Convert recorded speech into text using Sarvam AI."""

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        raise ValueError("Sarvam API key is not configured.")

    client = SarvamAI(
        api_subscription_key=api_key
    )

    response = client.speech_to_text.transcribe(
        file=audio_file,
        model="saaras:v4",
        mode="transcribe",
        language_code="unknown",
    )

    return {
        "transcript": response.transcript,
        "language_code": response.language_code,
    }
