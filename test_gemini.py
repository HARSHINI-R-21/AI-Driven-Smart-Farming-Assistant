
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Create Gemini client
client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Reply with exactly: Gemini connection successful!"
    )

    print("Gemini API connection successful!")
    print("Response:", response.text)

except Exception as error:
    print("Gemini API test failed.")
    print("Error type:", type(error).__name__)
    print("Please share the error message, but never share your API key.")

finally:
    client.close()
