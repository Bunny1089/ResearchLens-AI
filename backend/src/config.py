import os

# Application Settings
APP_NAME = "ResearchLens AI"
APP_SUBTITLE = "Intelligent RAG Assistant for Academic Research"

# Model Configurations
GEMINI_MODEL = "gemini-2.0-flash"
EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
USE_MOCK_AI = True

# Directory Configurations
# In FastAPI backend, BASE_DIR goes three levels up to point to the root project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHROMA_DB_DIR = os.path.join(DATA_DIR, "chromadb")
ANALYTICS_FILE = os.path.join(DATA_DIR, "analytics.json")

# Chunking Configurations
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
