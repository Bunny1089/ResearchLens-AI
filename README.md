# 🔬 ResearchLens AI
### *Intelligent Retrieval-Augmented Generation (RAG) Assistant for Academic Research*

ResearchLens AI is a production-ready, modular full-stack web application designed to accelerate literature reviews and academic research. Using a state-of-the-art **Retrieval-Augmented Generation (RAG)** pipeline, the platform extracts, chunks, embeds, and indexes research paper PDFs locally, allowing researchers to query multiple documents, generate structured peer-review style summaries, perform comparative analyses, identify research gaps, and view real-time performance analytics.

The application features a high-fidelity, responsive **Glassmorphic User Interface** inspired by **Notion**, **Perplexity**, and **Google NotebookLM**, utilizing smooth animations, hover effects, professional typography (Inter and Outfit), and collapsible navigation.

---

## 🏗️ Project Architecture & Workflow

The system follows a strict modular design to maintain clean boundaries between ingestion, vector database management, LLM orchestration, and user interface rendering.

```
                  ┌─────────────────────────────────────┐
                  │          Upload PDF Papers          │
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │    Document Ingestion & Cleaning    │  (PyMuPDF / fitz)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │    Recursive Chunking & Text Split  │  (LangChain)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │     Local Embedding Generation      │  (BAAI/bge-small-en-v1.5)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │       Vector Index Storage          │  (ChromaDB)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │    Context Retrieval & Citations    │  (MMR Searcher)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │   Gemini 2.0 Flash Reasoning Chain  │  (LangChain-Google-GenAI)
                  └──────────────────┬──────────────────┘
                                     ▼
                  ┌─────────────────────────────────────┐
                  │  React Glassmorphic Workspace View  │  (FastAPI REST APIs)
                  └─────────────────────────────────────┘
```

---

## 📂 Project Directory Structure

```
ResearchLens-AI/
├── data/                       # Local data store (preserved)
│   ├── chromadb/               # ChromaDB vector index collections
│   ├── models/                 # Cached Hugging Face embedding model files
│   └── analytics.json          # Persistent usage metrics
├── backend/                    # FastAPI python web server
│   ├── src/                    # Core source package
│   │   ├── __init__.py
│   │   ├── config.py           # Directory configurations and system parameters
│   │   ├── pdf_processor.py    # PDF text extractor and sanitization utilities
│   │   ├── vector_store.py     # Text chunker and local vector database operations
│   │   ├── rag_engine.py       # Core LLM prompt configurations and orchestration
│   │   └── analytics.py        # Event tracker and statistics collector
│   ├── main.py                 # FastAPI router and Pydantic schemas
│   ├── verify_rag.py           # Backend diagnostics script
│   └── requirements.txt        # Backend python dependencies
├── frontend/                   # React + TypeScript + Vite + Tailwind CSS dashboard
│   ├── public/                 # Static asset folder
│   ├── src/
│   │   ├── components/         # Shared React widgets (Layout, Sidebar, Markdown)
│   │   ├── services/           # API fetch client wrapper interfacing backend
│   │   ├── pages/              # Core tab panels (Dashboard, Chat, Summarizer...)
│   │   ├── App.tsx             # Main layout, collapsible nav, and shared state router
│   │   ├── index.css           # Tailwind custom overrides and glassmorphism helpers
│   │   └── main.tsx            # DOM element mount node
│   ├── tailwind.config.js      # CSS contents content pathing
│   ├── vite.config.ts          # Vite build options
│   └── package.json            # React node packages manifest
├── .gitignore                  # Root Git ignore rules
└── README.md                   # Project documentation
```

---

## 🛠️ Setup & Installation

Follow these steps to configure the project on your local machine:

### Prerequisites
*   Python 3.10 to 3.14.
*   Node.js (v18+ recommended) and npm.
*   A Gemini API Key (obtained from [Google AI Studio](https://aistudio.google.com/)).

---

## 🚀 Running the Backend (FastAPI)

1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Activate your virtual environment (e.g. using `uv` or standard Python `venv`):
   ```bash
   # Activate virtual environment
   # Windows:
   ..\.venv\Scripts\activate
   # Unix/Mac:
   source ../.venv/bin/activate
   ```
3. Install the backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set your Gemini API Key in the environment:
   *   **Windows (PowerShell):** `$env:GEMINI_API_KEY="your_api_key"`
   *   **Windows (CMD):** `set GEMINI_API_KEY=your_api_key`
   *   **Linux/Mac:** `export GEMINI_API_KEY="your_api_key"`
5. (Optional) Run the diagnostic tests to verify dependencies and vector indexing:
   ```bash
   python verify_rag.py
   ```
6. Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
   *The backend will be running at `http://localhost:8000`. You can inspect the interactive OpenAPI documentation at `http://localhost:8000/docs`.*

---

## 🖥️ Running the Frontend (React + Vite)

1. Open a new terminal window and navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install the node packages:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
   *The frontend will compile and start at `http://localhost:5173`. Open this URL in your browser to interact with the application.*

---

## 📸 Core Features & Pages

*   **📂 Dashboard**: Drag-and-drop file uploader with pipeline steps animation. Displays your active collections and total chunk load metrics.
*   **💬 Research Chat**: Ask complex queries scoped to the entire collection or specific papers. Badges expand to inspect cited passages.
*   **📄 Summarizer**: Generate structured, peer-review style summaries. Export reports directly to Markdown files.
*   **⚖️ Comparative Analysis**: Side-by-side matrices comparing selected documents. Support custom comparison angles.
*   **💡 Research Gaps**: Auto-synthesizes limitations across documents and drafts hypotheses for new projects.
*   **📊 Analytics**: Premium custom SVG charts displaying document volume and latency speed timelines.
*   **⚙️ Settings**: Manage model settings and test API keys in real time.
