from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import google.generativeai as genai
import os
from dotenv import load_dotenv
load_dotenv()
import traceback


def rag_query(file_path: str, question: str):
    """Load a PDF, build a simple vector store with HuggingFace embeddings,
    retrieve relevant passages, and ask Gemini to answer using that context.
    Raises RuntimeError on failures so FastAPI returns a 500 with server logs
    describing the root cause.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY not found in environment variables")

    # Configure Gemini client
    genai.configure(api_key=api_key, transport='rest')

    try:
        model = genai.GenerativeModel('models/gemini-2.5-flash')
    except Exception:
        tb = traceback.format_exc()
        print("Failed to instantiate Gemini model in RAG. Traceback:\n", tb)
        try:
            print("Available models:", [m.name for m in genai.list_models()])
        except Exception:
            print("Could not list models in RAG either.")
        raise RuntimeError("Failed to instantiate Gemini model for RAG. See server logs.")

    try:
        # Load PDF and create vector store
        loader = PyPDFLoader(file_path)
        pages = loader.load()

        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )

        db = FAISS.from_documents(pages, embeddings)

        retriever = db.as_retriever()
        docs = retriever.get_relevant_documents(question)

        # Build prompt
        context = "\n\n".join([d.page_content for d in docs[:4]])
        prompt = f"Use the following extracted document snippets to answer the question.\n\nContext:\n{context}\n\nQuestion: {question}\n\nAnswer:"

        # Ask Gemini
        response = model.generate_content(prompt)
        return getattr(response, 'text', str(response))

    except Exception:
        tb = traceback.format_exc()
        print("Error in rag_query:\n", tb)
        raise RuntimeError("Document analysis failed. See server logs for details.")


