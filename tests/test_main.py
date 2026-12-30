import sys
import pytest
from unittest.mock import MagicMock, patch

# Mock unavailable third-party modules before importing backend.main
class MockBaseModel:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)
    def dict(self):
        return self.__dict__

class MockFastAPI:
    def __init__(self, *args, **kwargs):
        pass
    def add_middleware(self, *args, **kwargs):
        pass
    def get(self, *args, **kwargs):
        return lambda f: f
    def post(self, *args, **kwargs):
        return lambda f: f
    def delete(self, *args, **kwargs):
        return lambda f: f

class MockHTTPException(Exception):
    def __init__(self, status_code=500, detail=""):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail

mock_pydantic = MagicMock()
mock_pydantic.BaseModel = MockBaseModel

mock_fastapi = MagicMock()
mock_fastapi.FastAPI = MockFastAPI
mock_fastapi.HTTPException = MockHTTPException

mock_modules = {
    'fastapi': mock_fastapi,
    'fastapi.middleware': MagicMock(),
    'fastapi.middleware.cors': MagicMock(),
    'pydantic': mock_pydantic,
    'fitz': MagicMock(),
    'langchain_chroma': MagicMock(),
    'langchain_core': MagicMock(),
    'langchain_core.documents': MagicMock(),
    'langchain_google_genai': MagicMock(),
    'langchain_huggingface': MagicMock(),
    'langchain_text_splitters': MagicMock(),
}

@pytest.fixture(autouse=True, scope="module")
def mock_external_deps():
    with patch.dict(sys.modules, mock_modules):
        yield

def test_pydantic_schemas_and_rag_engine():
    with patch.dict(sys.modules, mock_modules):
        from backend.main import (
            get_rag_engine,
            ConfigUpdate,
            ChatQuery,
            SummarizeRequest,
            CompareRequest,
            GapsRequest,
            app_settings
        )

        # Test Pydantic model instantiations
        config = ConfigUpdate(api_key="test-key-12345", ai_model="gemini-pro", use_mock_ai=False)
        assert config.api_key == "test-key-12345"
        assert config.ai_model == "gemini-pro"
        assert config.use_mock_ai is False

        chat_q = ChatQuery(query="What is attention?", filter_file="paper.pdf")
        assert chat_q.query == "What is attention?"
        assert chat_q.filter_file == "paper.pdf"

        sum_req = SummarizeRequest(filename="paper.pdf")
        assert sum_req.filename == "paper.pdf"

        cmp_req = CompareRequest(filenames=["p1.pdf", "p2.pdf"], focus_query="methods")
        assert cmp_req.filenames == ["p1.pdf", "p2.pdf"]
        assert cmp_req.focus_query == "methods"

        gaps_req = GapsRequest(filenames=["p1.pdf", "p2.pdf"])
        assert gaps_req.filenames == ["p1.pdf", "p2.pdf"]

        # Test get_rag_engine returns a RAGEngine configured with app_settings
        app_settings["use_mock_ai"] = True
        app_settings["ai_model"] = "gemini-2.0-flash"
        app_settings["api_key"] = "secret-key"

        with patch("backend.main.RAGEngine") as mock_rag_cls:
            mock_instance = MagicMock()
            mock_rag_cls.return_value = mock_instance

            engine = get_rag_engine()
            assert engine == mock_instance
            mock_rag_cls.assert_called_once()
            _, kwargs = mock_rag_cls.call_args
            assert kwargs["use_mock_ai"] is True
            assert kwargs["ai_model"] == "gemini-2.0-flash"
            assert kwargs["api_key"] == "secret-key"

def test_config_endpoints():
    with patch.dict(sys.modules, mock_modules):
        from backend.main import get_config, update_config, test_config, app_settings

        app_settings["api_key"] = "abcdefghijkl12345"
        app_settings["ai_model"] = "gemini-2.0-flash"
        app_settings["use_mock_ai"] = True

        # Test GET /api/config
        cfg = get_config()
        assert cfg["use_mock_ai"] is True
        assert cfg["ai_model"] == "gemini-2.0-flash"
        assert cfg["api_key_configured"] is True
        assert cfg["masked_api_key"] == "abcd...2345"

        # Test POST /api/config update
        from backend.main import ConfigUpdate
        update_payload = ConfigUpdate(api_key="newkey98765", ai_model="gemini-pro", use_mock_ai=False)
        res = update_config(update_payload)
        assert res["status"] == "success"
        assert app_settings["api_key"] == "newkey98765"
        assert app_settings["ai_model"] == "gemini-pro"
        assert app_settings["use_mock_ai"] is False

        # Test POST /api/config/test failure case
        test_res = test_config({"api_key": "", "ai_model": "gemini-pro"})
        assert test_res["status"] == "error"
        assert "API Key is required" in test_res["message"]

        # Test POST /api/config/test success case
        with patch("backend.main.RAGEngine") as mock_rag_cls:
            mock_llm = MagicMock()
            mock_rag_cls.return_value.get_llm.return_value = mock_llm
            test_res_success = test_config({"api_key": "valid-key", "ai_model": "gemini-pro"})
            assert test_res_success["status"] == "success"
            mock_llm.invoke.assert_called_once_with("Hi")

def test_library_and_chat_endpoints():
    with patch.dict(sys.modules, mock_modules):
        from backend.main import get_library, delete_file, chat_qa, ChatQuery, HTTPException

        with patch("backend.main.vsm") as mock_vsm, patch("backend.main.analytics") as mock_analytics:
            mock_vsm.get_db_stats.return_value = {"total_papers": 2, "papers": [{"filename": "a.pdf"}]}
            stats = get_library()
            assert stats["total_papers"] == 2
            assert stats["papers"][0]["filename"] == "a.pdf"

            # Test delete_file success & 404 error
            mock_vsm.delete_document.return_value = True
            del_res = delete_file("a.pdf")
            assert del_res["status"] == "success"
            mock_analytics.remove_paper_metrics.assert_called_once_with("a.pdf")

            mock_vsm.delete_document.return_value = False
            with pytest.raises(HTTPException) as exc_info:
                delete_file("nonexistent.pdf")
            assert exc_info.value.status_code == 404

            # Test chat_qa endpoint
            with patch("backend.main.get_rag_engine") as mock_get_rag:
                mock_rag = MagicMock()
                mock_rag.answer_question.return_value = ("Answer text", [MagicMock(page_content="content", metadata={"source": "a.pdf", "page": 1})])
                mock_get_rag.return_value = mock_rag

                q = ChatQuery(query="Hello", filter_file=None)
                res = chat_qa(q)
                assert res["answer"] == "Answer text"
                assert len(res["citations"]) == 1
