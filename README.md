# 🔬 ResearchLens AI

### An AI-powered research workspace for analyzing academic papers with RAG

**ResearchLens AI** is a full-stack application that helps researchers explore and analyze academic literature faster. Upload research papers, ask questions across multiple PDFs, generate structured summaries, compare studies, identify research gaps, and explore usage analytics—all through an intelligent **Retrieval-Augmented Generation (RAG)** pipeline.

> **PDFs → Text Extraction → Chunking → Embeddings → ChromaDB → Retrieval → Gemini → Research Insights**

---

## ✨ What can ResearchLens AI do?

* 📄 **Upload and process research papers**
* 💬 **Ask questions across multiple PDFs**
* 🔎 **Retrieve relevant document context with citations**
* 📝 **Generate structured research summaries**
* ⚖️ **Compare multiple research papers side by side**
* 💡 **Identify limitations and potential research gaps**
* 📊 **Track document and query analytics**
* ⚙️ **Manage model and API configuration**

---

## 🖼️ Application Preview

> Add screenshots of your Dashboard, Research Chat, Comparative Analysis, and Analytics pages here.

```text
assets/
├── dashboard.png
├── research-chat.png
├── comparison.png
└── analytics.png
```

---

# 🧠 How It Works

```mermaid
flowchart TD
    A[📄 Upload Research Papers] --> B[PyMuPDF Text Extraction]
    B --> C[LangChain Chunking]
    C --> D[BAAI BGE Embeddings]
    D --> E[(ChromaDB Vector Store)]
    E --> F[MMR Context Retrieval]
    F --> G[Google Gemini]
    G --> H[💡 ResearchLens AI Workspace]

    H --> I[💬 Research Chat]
    H --> J[📝 Paper Summaries]
    H --> K[⚖️ Comparative Analysis]
    H --> L[💡 Research Gap Discovery]
    H --> M[📊 Analytics]
```

### The RAG Pipeline

1. **Upload** one or multiple academic PDFs.
2. **PyMuPDF** extracts and cleans the document text.
3. **LangChain** splits the content into manageable chunks.
4. **BAAI/bge-small-en-v1.5** converts chunks into vector embeddings.
5. **ChromaDB** stores and indexes the embeddings locally.
6. **MMR retrieval** finds relevant and diverse context for a query.
7. **Google Gemini** generates a response grounded in the retrieved research content.
8. The result is returned through the **React-based ResearchLens workspace**.

---

# 🏗️ Architecture

```text
┌──────────────────────────────────────────────────────┐
│                    React Frontend                    │
│       React • TypeScript • Vite • Tailwind CSS       │
└──────────────────────────┬───────────────────────────┘
                           │ REST API
                           ▼
┌──────────────────────────────────────────────────────┐
│                   FastAPI Backend                    │
│        API • Document Processing • RAG Logic         │
└───────────────┬──────────────────────┬───────────────┘
                │                      │
                ▼                      ▼
     ┌──────────────────┐    ┌──────────────────────┐
     │  RAG Pipeline    │    │   Analytics Engine   │
     │                  │    │                      │
     │ PyMuPDF          │    │ Query Metrics        │
     │ LangChain        │    │ Chunk Statistics     │
     │ BGE Embeddings   │    │ Usage Tracking       │
     │ ChromaDB         │    └──────────────────────┘
     │ MMR Retrieval    │
     │ Gemini           │
     └──────────────────┘
```

---

# 🛠️ Tech Stack

| Category            | Technologies                                      |
| ------------------- | ------------------------------------------------- |
| **Frontend**        | React, TypeScript, Vite, Tailwind CSS             |
| **Backend**         | Python, FastAPI, Uvicorn                          |
| **RAG Framework**   | LangChain                                         |
| **PDF Processing**  | PyMuPDF                                           |
| **Embeddings**      | BAAI/bge-small-en-v1.5                            |
| **Vector Database** | ChromaDB                                          |
| **LLM**             | Google Gemini                                     |
| **Analytics**       | Custom analytics engine                           |
| **UI**              | Glassmorphic interface with responsive navigation |

---

# 📂 Project Structure

```text
ResearchLens-AI/
│
├── backend/
│   ├── src/
│   │   ├── config.py
│   │   ├── pdf_processor.py
│   │   ├── vector_store.py
│   │   ├── rag_engine.py
│   │   └── analytics.py
│   │
│   ├── main.py
│   ├── verify_rag.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.tsx
│   │   └── main.tsx
│   │
│   └── package.json
│
├── data/
│   ├── chromadb/
│   ├── models/
│   └── analytics.json
│
├── .gitignore
└── README.md
```

---

# 🚀 Getting Started

## Prerequisites

* **Python 3.11 recommended**
* **Node.js 18+**
* npm
* A **Google Gemini API Key**

---

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/Bunny1089/ResearchLens-AI.git
cd ResearchLens-AI
```

---

## 2️⃣ Configure the Backend

Create and activate a Python virtual environment:

### Windows

```powershell
py -3.11 -m venv researchlens_venv
.\researchlens_venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r backend/requirements.txt
```

Set your Gemini API key:

```powershell
$env:GEMINI_API_KEY="your_api_key"
```

Start the FastAPI server:

```powershell
python -m uvicorn backend.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 3️⃣ Configure the Frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

---

# 📊 Core Modules

### 💬 Research Chat

Ask questions across your uploaded research papers. The system retrieves relevant document chunks and generates responses using Gemini with source-aware context.

### 📝 Structured Summarization

Generate organized summaries to quickly understand research objectives, methodology, findings, and limitations.

### ⚖️ Comparative Analysis

Compare multiple papers using custom analysis criteria and structured side-by-side outputs.

### 💡 Research Gap Discovery

Analyze limitations and patterns across papers to identify potential research opportunities and hypotheses.

### 📊 Analytics

Track document processing, chunk volumes, query activity, and performance metrics.

---

# 🎯 Why This Project?

Academic literature reviews often require reading and comparing large volumes of research papers. **ResearchLens AI explores how Retrieval-Augmented Generation can make this process more interactive and efficient** by combining local document retrieval with LLM-based analysis.

Instead of relying solely on an LLM's general knowledge, the system retrieves relevant content from the uploaded research papers before generating a response.

This makes the application a practical implementation of:

* Retrieval-Augmented Generation
* Semantic Search
* Vector Databases
* Embedding Models
* LLM Orchestration
* Full-Stack AI Applications

---

# 🔮 Future Improvements

* [ ] Multi-user authentication
* [ ] Cloud-based document storage
* [ ] Persistent user research workspaces
* [ ] Citation export in academic formats
* [ ] Support for additional LLM providers
* [ ] Advanced research visualization
* [ ] Docker deployment
* [ ] Cloud deployment

---

## 👨‍💻 Author

**Kulmeet Singh Chauhan**

B.Tech Computer Science Engineering (AI/ML)

Interested in building practical AI systems using **RAG, LLMs, Agentic AI, Computer Vision, and Full-Stack Development**.

⭐ If you found this project interesting, consider giving the repository a star!
