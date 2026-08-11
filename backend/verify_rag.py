import warnings
# Ignore torchvision optional dependency and DLL load warnings
warnings.filterwarnings("ignore", category=UserWarning, module="torchvision")
warnings.filterwarnings("ignore", message=".*Failed to load image Python extension.*")

import os
import sys
import time

def run_diagnostics():
    print("=== RESEARCHLENS AI DIAGNOSTICS ===")
    
    # 1. Check Python and environment
    print(f"Python Version: {sys.version}")
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        print("Gemini API Key: Found (starts with", api_key[:4], "...)")
    else:
        print("Gemini API Key: NOT FOUND in environment variables!")
        
    # 2. Try importing dependencies
    try:
        import fitz
        print("PyMuPDF (fitz): Imported successfully.")
    except ImportError as e:
        print(f"PyMuPDF Import FAILED: {str(e)}")
        
    try:
        import chromadb
        print("ChromaDB: Imported successfully.")
    except ImportError as e:
        print(f"ChromaDB Import FAILED: {str(e)}")
        
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        print("langchain-huggingface: Imported successfully.")
    except ImportError as e:
        print(f"langchain-huggingface Import FAILED: {str(e)}")
        
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        print("langchain-google-genai: Imported successfully.")
    except ImportError as e:
        print(f"langchain-google-genai Import FAILED: {str(e)}")
        
    # 3. Try loading custom modules
    try:
        from backend.src.config import EMBEDDING_MODEL_NAME, GEMINI_MODEL
        from backend.src.pdf_processor import PDFProcessor
        from backend.src.vector_store import VectorStoreManager
        from backend.src.rag_engine import RAGEngine
        from backend.src.analytics import AnalyticsTracker
        print("Custom src modules: Imported successfully.")
    except Exception as e:
        print(f"Custom modules Import FAILED: {str(e)}")
        return
        
    # 4. Try initializing models
    print("\n--- Initializing Vector Store ---")
    print("Loading BAAI/bge-small-en-v1.5 embeddings... (this might download the model if not cached)")
    t0 = time.time()
    try:
        vsm = VectorStoreManager()
        db = vsm.get_db()
        print(f"Vector Store Manager loaded in {time.time() - t0:.2f} seconds.")
        print(f"Current db stats: {vsm.get_db_stats()}")
    except Exception as e:
        print(f"Vector Store Manager initialization FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return

    # 5. Try indexing dummy document
    print("\n--- Running Ingestion Test ---")
    try:
        mock_pages = [
            {
                "text": "ResearchLens AI is a production-ready application for academic research. It uses ChromaDB as a vector store and Gemini 2.0 Flash for retrieval-augmented generation.",
                "page_number": 1,
                "source": "diagnostic_test_doc.pdf"
            },
            {
                "text": "The embeddings model specified is BAAI/bge-small-en-v1.5 which runs locally. Hugging Face models are cached in the local data directory.",
                "page_number": 2,
                "source": "diagnostic_test_doc.pdf"
            }
        ]
        print("Adding mock pages to vector database...")
        chunks_added = vsm.add_documents(mock_pages)
        print(f"Successfully added {chunks_added} chunks to ChromaDB.")
        print(f"Updated db stats: {vsm.get_db_stats()}")
    except Exception as e:
        print(f"Mock document ingestion FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return

    # 6. Try running query
    print("\n--- Running Gemini RAG Query Test ---")
    try:
        rag = RAGEngine(vsm)
        query = "What embeddings model does ResearchLens AI use, and where are they cached?"
        print(f"Query: '{query}'")
        print("Invoking Gemini RAG chain...")
        t0 = time.time()
        answer, docs = rag.answer_question(query)
        print(f"Answer received in {time.time() - t0:.2f} seconds:")
        print(f"--- ANSWER ---\n{answer}\n--------------")
        print("Citations retrieved:")
        for idx, doc in enumerate(docs):
            print(f"  [{idx+1}] File: {doc.metadata.get('source')} | Page: {doc.metadata.get('page')}")
    except Exception as e:
        print(f"RAG query FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return

    # 7. Clean up mock data
    print("\n--- Cleaning Up Mock Data ---")
    try:
        vsm.delete_document("diagnostic_test_doc.pdf")
        print("Mock documents removed from ChromaDB.")
        print(f"Final db stats: {vsm.get_db_stats()}")
    except Exception as e:
        print(f"Clean up FAILED: {str(e)}")

    print("\n=== DIAGNOSTICS COMPLETED SUCCESSFULLY ===")

if __name__ == "__main__":
    run_diagnostics()
