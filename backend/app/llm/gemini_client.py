import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please add it to your .env file."
    )

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def ask_gemini(prompt):

    try:

        response = model.generate_content(prompt)

        print("\n========== GEMINI RESPONSE ==========")
        print(response)
        print("=====================================\n")

        if hasattr(response, "text") and response.text:
            return response.text

        if hasattr(response, "candidates") and response.candidates:

            candidate = response.candidates[0]

            if (
                hasattr(candidate, "content")
                and candidate.content
                and hasattr(candidate.content, "parts")
                and candidate.content.parts
            ):
                return candidate.content.parts[0].text

        return "Gemini returned an empty response."

    except Exception as e:

        print("\n========== GEMINI ERROR ==========")
        print(type(e).__name__)
        print(e)
        print("==================================\n")

        raise