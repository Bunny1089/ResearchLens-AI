import sys
import os
import importlib
from unittest.mock import MagicMock, patch
import pytest

class MockDocument:
    def __init__(self, page_content, metadata=None):
        self.page_content = page_content
        self.metadata = metadata or {}

@pytest.fixture
def mock_external_modules():
    doc_mock = MagicMock()
    doc_mock.Document = MockDocument
    modules = {
        "langchain_core": MagicMock(),
        "langchain_core.documents": doc_mock,
        "langchain_core.prompts": MagicMock(),
        "langchain_core.output_parsers": MagicMock(),
        "langchain_google_genai": MagicMock(),
        "langchain_chroma": MagicMock(),
        "langchain_huggingface": MagicMock(),
        "langchain_text_splitters": MagicMock(),
    }
    with patch.dict(sys.modules, modules):
        import backend.src.rag_engine as rag_mod
        importlib.reload(rag_mod)
        yield rag_mod

def test_rag_engine_use_mock_property(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm)
    
    assert engine.use_mock is True
    
    engine.use_mock = False
    assert engine.use_mock is False

    engine_explicit = rag_engine_mod.RAGEngine(vector_store_manager=vsm, use_mock_ai=True)
    assert engine_explicit.use_mock is True

def test_get_llm_import_error(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm)
    
    with patch.object(rag_engine_mod, "HAS_GEMINI", False):
        with pytest.raises(ImportError, match="langchain-google-genai is not installed"):
            engine.get_llm()

def test_get_llm_value_error_no_key(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm, api_key="", ai_model="gemini-test")
    
    with patch.object(rag_engine_mod, "HAS_GEMINI", True), \
         patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": ""}, clear=True):
        with pytest.raises(ValueError, match="Gemini API key is not configured"):
            engine.get_llm()

def test_get_llm_success(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm, api_key="fake-api-key", ai_model="gemini-test")
    
    with patch.object(rag_engine_mod, "HAS_GEMINI", True), \
         patch("backend.src.rag_engine.ChatGoogleGenerativeAI") as mock_chat:
        llm = engine.get_llm()
        mock_chat.assert_called_once_with(
            model="gemini-test",
            google_api_key="fake-api-key",
            temperature=0.2,
            max_output_tokens=4096
        )
        assert llm == mock_chat.return_value

def test_get_sentence_excerpts(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm)
    
    text = "Sentence one. Sentence two. Sentence three."
    excerpt = engine._get_sentence_excerpts(text, count=2)
    assert excerpt == "Sentence one. Sentence two."

    short_text = "No periods here"
    excerpt_short = engine._get_sentence_excerpts(short_text, count=2)
    assert "No periods here" in excerpt_short

def test_run_mock_qa(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm)
    
    from langchain_core.documents import Document
    docs = [
        Document(page_content="Deep learning is powerful. It learns representations.", metadata={"source": "ai_paper.pdf", "page": 5}),
        Document(page_content="Transformers use attention. Attention is all you need.", metadata={"source": "ai_paper.pdf", "page": 6})
    ]
    
    response = engine._run_mock_qa("What is deep learning?", docs)
    assert "Literature Q&A Analysis" in response
    assert "What is deep learning?" in response
    assert "ai_paper.pdf" in response
    assert "Page 5" in response
    assert "Deep learning is powerful." in response

def test_answer_question_no_docs(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    vsm.similarity_search.return_value = []
    
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm)
    answer, docs = engine.answer_question("What is Q?", active_file=None)
    
    vsm.similarity_search.assert_called_once_with("What is Q?", k=6, filter_file=None)
    assert "No relevant research papers have been uploaded or indexed yet" in answer
    assert docs == []

def test_answer_question_mock_mode(mock_external_modules):
    rag_engine_mod = mock_external_modules
    from backend.src.vector_store import VectorStoreManager
    vsm = MagicMock(spec=VectorStoreManager)
    from langchain_core.documents import Document
    doc = Document(page_content="Machine learning is a subset of AI.", metadata={"source": "ml.pdf", "page": 1})
    vsm.similarity_search.return_value = [doc]
    
    engine = rag_engine_mod.RAGEngine(vector_store_manager=vsm, use_mock_ai=True)
    
    with patch("time.sleep", return_value=None) as mock_sleep:
        answer, docs = engine.answer_question("Explain ML", active_file="ml.pdf")
        mock_sleep.assert_called_once_with(1.0)
    
    vsm.similarity_search.assert_called_once_with("Explain ML", k=6, filter_file="ml.pdf")
    assert "Literature Q&A Analysis" in answer
    assert docs == [doc]
