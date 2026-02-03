import os
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai
import traceback


def legal_chat(prompt: str) -> str:
    # Validate API key early and raise an exception so FastAPI returns 500
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY not found in environment variables")

    # Configure the Gemini API
    genai.configure(
        api_key=api_key,
        transport='rest'
    )

    # Try to instantiate the model; if it fails, list available models for debugging
    try:
        # Use a valid model name available to the API key
        model = genai.GenerativeModel('models/gemini-2.5-flash')
    except Exception:
        # Capture full traceback to logs and raise an informative error
        tb = traceback.format_exc()
        print("Failed to instantiate Gemini model. Traceback:\n", tb)
        try:
            models = genai.list_models()
            available = [m.name for m in models]
            print("Available models:", available)
        except Exception:
            print("Could not list models (list_models failed).")
        raise RuntimeError("Failed to instantiate Gemini model. See server logs for details.")

    # Build prompt and generate
    formatted_prompt = f"""As a legal assistant, please provide accurate and professional advice:

Question: {prompt}

Answer:"""

    try:
        response = model.generate_content(
            formatted_prompt,
            generation_config={
                'temperature': 0.7,
                'top_p': 1,
                'top_k': 40,
                'max_output_tokens': 1024,
            }
        )
        return getattr(response, 'text', str(response))
    except Exception:
        tb = traceback.format_exc()
        print("Error during generate_content:\n", tb)
        return f"DEBUG TRACEBACK:\n{tb}"