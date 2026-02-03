import os
import google.generativeai as genai
from dotenv import load_dotenv
import traceback

load_dotenv()

def generate_document(data):
    """
    Generates a legal document based on the provided data using Gemini.
    data matches: {'type': 'NDA', 'partyA': 'Name', 'partyB': 'Name'}
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY not found in environment variables")

    # Configure the Gemini API
    genai.configure(api_key=api_key, transport='rest')

    try:
        model = genai.GenerativeModel('models/gemini-2.5-flash')
    except Exception:
        tb = traceback.format_exc()
        print("Failed to instantiate Gemini model in document_generator. Traceback:\n", tb)
        raise RuntimeError("Failed to instantiate Gemini model for Document Generation.")

    doc_type = data.get('type', 'Document')
    party_a = data.get('partyA', 'Party A')
    party_b = data.get('partyB', 'Party B')

    prompt = f"""You are a professional legal assistant. Please generate a formal {doc_type}.

    Parties involved:
    - Party A: {party_a}
    - Party B: {party_b}

    Please write a complete, professional {doc_type} suitable for general legal purposes. 
    Ensure it includes standard clauses relevant to a {doc_type}.
    """

    try:
        response = model.generate_content(prompt)
        return getattr(response, 'text', str(response))
    except Exception:
        tb = traceback.format_exc()
        print("Error during document generation:\n", tb)
        raise RuntimeError("Failed to generate document via Gemini API.")