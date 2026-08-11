import os
import time
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.src.config import APP_NAME, APP_SUBTITLE, GEMINI_MODEL, USE_MOCK_AI
from backend.src.pdf_processor import PDFProcessor
from backend.src.vector_store import VectorStoreManager
from backend.src.rag_engine import RAGEngine
from backend.src.analytics import AnalyticsTracker

app = FastAPI(title=APP_NAME, description=APP_SUBTITLE)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
vsm = VectorStoreManager()
pdf_processor = PDFProcessor()
analytics = AnalyticsTracker()

# In-memory settings state
app_settings = {
    "use_mock_ai": USE_MOCK_AI,
    "ai_model": GEMINI_MODEL,
    "api_key": os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
}

# Helpers
def get_rag_engine() -> RAGEngine:
    """Instantiates a RAGEngine with current configuration parameters."""
    return RAGEngine(
        vector_store_manager=vsm,
        use_mock_ai=app_settings["use_mock_ai"],
        ai_model=app_settings["ai_model"],
        api_key=app_settings["api_key"]
    )

# Pydantic schemas
class ConfigUpdate(BaseModel):
    api_key: str
    ai_model: str
    use_mock_ai: bool

class ChatQuery(BaseModel):
    query: str
    filter_file: Optional[str] = None

class SummarizeRequest(BaseModel):
    filename: str

class CompareRequest(BaseModel):
    filenames: List[str]
    focus_query: Optional[str] = ""

class GapsRequest(BaseModel):
    filenames: List[str]

# ----------------- CONFIG ENDPOINTS -----------------

@app.get("/api/config")
def get_config():
    """Retrieve active configuration details."""
    api_key = app_settings["api_key"]
    masked_key = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "Not Configured"
    if not api_key:
        masked_key = ""
        
    return {
        "use_mock_ai": app_settings["use_mock_ai"],
        "ai_model": app_settings["ai_model"],
        "api_key_configured": bool(api_key),
        "masked_api_key": masked_key
    }

@app.post("/api/config")
def update_config(config: ConfigUpdate):
    """Apply updated configuration parameters."""
    app_settings["api_key"] = config.api_key
    app_settings["ai_model"] = config.ai_model
    app_settings["use_mock_ai"] = config.use_mock_ai
    
    if config.api_key:
        os.environ["GEMINI_API_KEY"] = config.api_key
        os.environ["GOOGLE_API_KEY"] = config.api_key
        
    return {"status": "success", "message": "Configuration updated successfully."}

@app.post("/api/config/test")
def test_config(payload: Dict[str, str]):
    """Tests the Gemini connection using the provided key and model."""
    test_key = payload.get("api_key", app_settings["api_key"])
    test_model = payload.get("ai_model", app_settings["ai_model"])
    
    if not test_key:
        return {"status": "error", "message": "API Key is required to test."}
        
    try:
        # Temporarily instantiate engine with test settings
        temp_rag = RAGEngine(vsm, use_mock_ai=False, ai_model=test_model, api_key=test_key)
        llm = temp_rag.get_llm()
        llm.invoke("Hi")
        return {"status": "success", "message": "Connection verified successfully!"}
    except Exception as e:
        return {"status": "error", "message": f"Connection test failed: {str(e)}"}

# ----------------- LIBRARY ENDPOINTS -----------------

@app.get("/api/files")
def get_library():
    """Retrieve list of indexed files and db stats."""
    stats = vsm.get_db_stats()
    return stats

@app.post("/api/files/upload")
async def upload_file(file: UploadFile = File(...)):
    """Uploads a PDF, runs the ingestion pipeline, and indexes it in ChromaDB."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    start_time = time.time()
    try:
        file_bytes = await file.read()
        filename = file.filename
        
        # 1. Parse and sanitize text
        pages_data = pdf_processor.parse_pdf_stream(file_bytes, filename)
        page_count = len(pages_data)
        
        if page_count == 0:
            raise HTTPException(status_code=400, detail="PDF has no extractable text.")
            
        # 2. Chunk, embed and index
        chunk_count = vsm.add_documents(pages_data)
        
        # 3. Log analytics
        duration = time.time() - start_time
        analytics.log_upload(filename, page_count, chunk_count, duration)
        
        return {
            "status": "success",
            "filename": filename,
            "page_count": page_count,
            "chunk_count": chunk_count,
            "duration_seconds": duration
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")

@app.delete("/api/files/{filename}")
def delete_file(filename: str):
    """Deletes a paper and its vector chunks from the index."""
    deleted = vsm.delete_document(filename)
    if not deleted:
        raise HTTPException(status_code=404, detail="File not found in index.")
        
    analytics.remove_paper_metrics(filename)
    return {"status": "success", "message": f"Document '{filename}' deleted from database."}

# ----------------- CORE RAG ENDPOINTS -----------------

@app.post("/api/chat")
def chat_qa(payload: ChatQuery):
    """Q&A endpoint retrieving relevant chunks and returning cited responses."""
    rag = get_rag_engine()
    start_time = time.time()
    
    try:
        answer, docs = rag.answer_question(payload.query, payload.filter_file)
        duration = time.time() - start_time
        
        # Extract citations
        citations = []
        seen_citations = set()
        for d in docs:
            source = d.metadata.get("source")
            page = d.metadata.get("page")
            key = (source, page)
            if key not in seen_citations:
                seen_citations.add(key)
                citations.append({
                    "source": source,
                    "page": page,
                    "excerpt": d.page_content[:300] + "..." if len(d.page_content) > 300 else d.page_content
                })
                
        # Log to analytics
        analytics.log_query(payload.query, len(citations), duration)
        
        return {
            "answer": answer,
            "citations": citations,
            "duration_seconds": duration
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query execution failed: {str(e)}")

@app.post("/api/summarize")
def summarize_document(payload: SummarizeRequest):
    """Generates structured summary of a single research paper."""
    rag = get_rag_engine()
    try:
        summary = rag.summarize_paper(payload.filename)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@app.post("/api/compare")
def compare_documents(payload: CompareRequest):
    """Performs side-by-side comparative reviews of multiple papers."""
    rag = get_rag_engine()
    try:
        comparison = rag.compare_papers(payload.filenames, payload.focus_query)
        return {"comparison": comparison}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")

@app.post("/api/gaps")
def identify_gaps(payload: GapsRequest):
    """Synthesizes gaps, limitations, and future directions into a proposals report."""
    rag = get_rag_engine()
    try:
        gaps_report = rag.identify_research_gaps(payload.filenames)
        return {"report": gaps_report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gap analysis failed: {str(e)}")

# ----------------- ANALYTICS ENDPOINTS -----------------

@app.get("/api/analytics")
def get_analytics():
    """Retrieve full usage metrics and query history logs."""
    metrics = analytics.get_metrics()
    return metrics

@app.delete("/api/analytics")
def reset_analytics():
    """Clear all logged events and usage logs."""
    analytics.clear_analytics()
    return {"status": "success", "message": "Analytics database reset."}
