import sys
import os
from unittest.mock import MagicMock, patch
import pytest

document_mod = MagicMock()
class MockDocument:
    def __init__(self, page_content, metadata):
        self.page_content = page_content
        self.metadata = metadata
document_mod.Document = MockDocument

text_splitters_mod = MagicMock()
class MockTextSplitter:
    def __init__(self, **kwargs):
        pass
    def split_documents(self, docs):
        return docs
text_splitters_mod.RecursiveCharacterTextSplitter = MockTextSplitter

huggingface_mod = MagicMock()
huggingface_mod.HuggingFaceEmbeddings = lambda *args, **kwargs: MagicMock()

chroma_mod = MagicMock()
mock_chroma_cls = MagicMock()
chroma_mod.Chroma = mock_chroma_cls

modules_to_patch = {
    "langchain_core": MagicMock(),
    "langchain_core.documents": document_mod,
    "langchain_text_splitters": text_splitters_mod,
    "langchain_huggingface": huggingface_mod,
    "langchain_chroma": chroma_mod,
}

@pytest.fixture(autouse=True)
def mock_external_modules():
    with patch.dict(sys.modules, modules_to_patch):
        yield

@pytest.fixture
def vector_manager(tmp_path):
    from backend.src.vector_store import VectorStoreManager
    with patch("backend.src.vector_store.CHROMA_DB_DIR", str(tmp_path / "chromadb")),\
         patch("backend.src.vector_store.os.makedirs"):
        manager = VectorStoreManager()
        yield manager

def test_init_and_get_db(vector_manager):
    assert vector_manager.chunk_size == 1000
    assert vector_manager.chunk_overlap == 200
    db = vector_manager.get_db()
    assert db is not None

def test_add_documents_empty(vector_manager):
    res = vector_manager.add_documents([])
    assert res == 0

def test_add_documents_valid(vector_manager):
    mock_db = MagicMock()
    mock_chroma_cls.return_value = mock_db
    
    pages = [{"text": "Hello world", "source": "test.pdf", "page_number": 1}]
    count = vector_manager.add_documents(pages)
    assert count == 1
    mock_db.add_documents.assert_called_once()

def test_delete_document_success(vector_manager):
    mock_db = MagicMock()
    mock_db.get.return_value = {"ids": ["id1", "id2"], "metadatas": []}
    mock_chroma_cls.return_value = mock_db
    
    success = vector_manager.delete_document("test.pdf")
    assert success is True
    mock_db.delete.assert_called_once_with(ids=["id1", "id2"])

def test_delete_document_not_found(vector_manager):
    mock_db = MagicMock()
    mock_db.get.return_value = {"ids": [], "metadatas": []}
    mock_chroma_cls.return_value = mock_db
    
    success = vector_manager.delete_document("test.pdf")
    assert success is False
    mock_db.delete.assert_not_called()

def test_delete_document_exception(vector_manager):
    mock_db = MagicMock()
    mock_db.get.side_effect = Exception("DB error")
    mock_chroma_cls.return_value = mock_db
    
    success = vector_manager.delete_document("test.pdf")
    assert success is False

def test_get_indexed_files(vector_manager):
    mock_db = MagicMock()
    mock_db.get.return_value = {
        "metadatas": [
            {"source": "paper1.pdf", "page": 1},
            {"source": "paper2.pdf", "page": 1},
            {"source": "paper1.pdf", "page": 2},
            None,
            {"other": "data"}
        ]
    }
    mock_chroma_cls.return_value = mock_db
    
    files = vector_manager.get_indexed_files()
    assert files == {"paper1.pdf", "paper2.pdf"}

def test_get_indexed_files_exception(vector_manager):
    mock_db = MagicMock()
    mock_db.get.side_effect = Exception("Error")
    mock_chroma_cls.return_value = mock_db
    
    files = vector_manager.get_indexed_files()
    assert files == set()

def test_get_db_stats(vector_manager):
    mock_db = MagicMock()
    mock_db.get.return_value = {
        "ids": ["id1", "id2"],
        "metadatas": [
            {"source": "paper1.pdf", "page": 1},
            {"source": "paper1.pdf", "page": 3}
        ]
    }
    mock_chroma_cls.return_value = mock_db
    
    stats = vector_manager.get_db_stats()
    assert stats["total_chunks"] == 2
    assert stats["total_files"] == 1
    assert stats["files_list"] == ["paper1.pdf"]
    assert stats["file_details"] == [{"filename": "paper1.pdf", "pages": 3}]

def test_get_db_stats_exception(vector_manager):
    mock_db = MagicMock()
    mock_db.get.side_effect = Exception("Error")
    mock_chroma_cls.return_value = mock_db
    
    stats = vector_manager.get_db_stats()
    assert stats["total_chunks"] == 0
    assert stats["total_files"] == 0
    assert stats["files_list"] == []
    assert stats["file_details"] == []

def test_similarity_search(vector_manager):
    mock_db = MagicMock()
    mock_db.max_marginal_relevance_search.return_value = ["doc1", "doc2"]
    mock_chroma_cls.return_value = mock_db
    
    res = vector_manager.similarity_search("AI query", k=2, filter_file="paper1.pdf")
    assert res == ["doc1", "doc2"]
    mock_db.max_marginal_relevance_search.assert_called_once_with(
        query="AI query",
        k=2,
        filter={"source": "paper1.pdf"}
    )

def test_clear_store(vector_manager, tmp_path):
    chroma_dir = tmp_path / "chromadb"
    chroma_dir.mkdir(parents=True, exist_ok=True)
    with patch("backend.src.vector_store.CHROMA_DB_DIR", str(chroma_dir)):
        vector_manager.clear_store()
        assert not chroma_dir.exists()

def test_clear_store_nonexistent(vector_manager, tmp_path):
    chroma_dir = tmp_path / "nonexistent"
    with patch("backend.src.vector_store.CHROMA_DB_DIR", str(chroma_dir)):
        vector_manager.clear_store()
        assert not chroma_dir.exists()
