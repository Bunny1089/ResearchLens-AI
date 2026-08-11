import os
import shutil
from typing import List, Dict, Any, Set
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from backend.src.config import CHROMA_DB_DIR, CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL_NAME

class VectorStoreManager:
    """Manages document chunking, embedding generation, and ChromaDB vector search indexing."""

    def __init__(self):
        self.persist_directory = CHROMA_DB_DIR
        self.chunk_size = CHUNK_SIZE
        self.chunk_overlap = CHUNK_OVERLAP
        
        # Configure HuggingFace Embeddings BAAI/bge-small-en-v1.5
        model_kwargs = {'device': 'cpu'}
        encode_kwargs = {'normalize_embeddings': True}  # standard for BGE models to enable cosine similarity
        
        cache_folder = os.path.join(os.path.dirname(CHROMA_DB_DIR), "models")
        os.makedirs(cache_folder, exist_ok=True)
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL_NAME,
            cache_folder=cache_folder,
            model_kwargs=model_kwargs,
            encode_kwargs=encode_kwargs
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def get_db(self) -> Chroma:
        """Returns the Chroma vector database instance."""
        return Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
            collection_name="research_papers"
        )

    def add_documents(self, parsed_pages: List[Dict[str, Any]]) -> int:
        """Chunks pages, generates embeddings, and adds them to ChromaDB.
        
        Args:
            parsed_pages: List of dictionaries containing page text and metadata.
            
        Returns:
            The number of chunks successfully indexed.
        """
        if not parsed_pages:
            return 0
            
        # Convert parsed pages into LangChain Documents
        documents = []
        for page in parsed_pages:
            doc = Document(
                page_content=page["text"],
                metadata={
                    "source": page["source"],
                    "page": page["page_number"]
                }
            )
            documents.append(doc)
            
        # Split documents into chunks
        chunks = self.text_splitter.split_documents(documents)
        
        # Write chunks to Chroma DB
        db = self.get_db()
        db.add_documents(chunks)
        
        return len(chunks)

    def delete_document(self, filename: str) -> bool:
        """Deletes all chunks associated with a specific filename.
        
        Args:
            filename: The name of the file to remove.
            
        Returns:
            True if deletion succeeded or no matching document was found, False otherwise.
        """
        try:
            db = self.get_db()
            results = db.get(where={"source": filename}, limit=100000)
            ids = results.get("ids", [])
            
            if ids:
                db.delete(ids=ids)
                return True
            return False
        except Exception as e:
            print(f"Error deleting document {filename} from vector store: {str(e)}")
            return False

    def get_indexed_files(self) -> Set[str]:
        """Retrieves the set of filenames currently stored in ChromaDB."""
        try:
            db = self.get_db()
            results = db.get(limit=100000)
            metadatas = results.get("metadatas", [])
            if not metadatas:
                return set()
            return {meta["source"] for meta in metadatas if meta and "source" in meta}
        except Exception as e:
            print(f"Error listing indexed files: {str(e)}")
            return set()

    def get_db_stats(self) -> Dict[str, Any]:
        """Gets stats about the current vector database (chunk count, file list)."""
        try:
            db = self.get_db()
            results = db.get(limit=100000)
            ids = results.get("ids", [])
            metadatas = results.get("metadatas", [])
            
            files = set()
            file_page_counts = {}
            
            for meta in metadatas:
                if meta and "source" in meta:
                    files.add(meta["source"])
                    page = meta.get("page", 1)
                    file_page_counts[meta["source"]] = max(file_page_counts.get(meta["source"], 0), page)
            
            return {
                "total_chunks": len(ids),
                "total_files": len(files),
                "files_list": list(files),
                "file_details": [{"filename": f, "pages": file_page_counts[f]} for f in files]
            }
        except Exception as e:
            print(f"Error gathering DB stats: {str(e)}")
            return {
                "total_chunks": 0,
                "total_files": 0,
                "files_list": [],
                "file_details": []
            }

    def similarity_search(self, query: str, k: int = 4, filter_file: str = None) -> List[Document]:
        """Performs semantic similarity search.
        
        Args:
            query: The natural language search query.
            k: The number of documents to retrieve.
            filter_file: Optional filename to restrict search to.
            
        Returns:
            A list of matching Documents with metadata.
        """
        db = self.get_db()
        search_filter = {"source": filter_file} if filter_file else None
        
        return db.max_marginal_relevance_search(
            query=query,
            k=k,
            filter=search_filter
        )

    def clear_store(self):
        """Clears the entire database directory, purging all indexed vectors."""
        if os.path.exists(self.persist_directory):
            shutil.rmtree(self.persist_directory)
            os.makedirs(self.persist_directory, exist_ok=True)
