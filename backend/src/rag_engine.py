import time
import os
import re
from typing import List, Dict, Any, Tuple
from langchain_core.documents import Document

from backend.src.config import GEMINI_MODEL, USE_MOCK_AI
from backend.src.vector_store import VectorStoreManager

# Try importing Gemini LLM libs, handle failure gracefully
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

class RAGEngine:
    """Orchestrates LLM calls to Google Gemini or simulates responses using mock RAG engines."""

    def __init__(self, vector_store_manager: VectorStoreManager, use_mock_ai: bool = None, ai_model: str = None, api_key: str = None):
        self.vector_store_manager = vector_store_manager
        self._use_mock_ai = use_mock_ai
        self._ai_model = ai_model
        self._api_key = api_key
        
    @property
    def use_mock(self) -> bool:
        """Determines if the mock engine should be used."""
        if self._use_mock_ai is not None:
            return self._use_mock_ai
        return USE_MOCK_AI or (not HAS_GEMINI)
        
    @use_mock.setter
    def use_mock(self, value: bool):
        self._use_mock_ai = value

    def get_llm(self) -> Any:
        """Constructs and returns a ChatGoogleGenerativeAI instance using settings."""
        if not HAS_GEMINI:
            raise ImportError("langchain-google-genai is not installed.")
            
        model_name = self._ai_model
        api_key = self._api_key
        
        if not model_name:
            model_name = GEMINI_MODEL
        if not api_key:
            api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
            
        if not api_key:
            raise ValueError("Gemini API key is not configured.")
            
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.2,
            max_output_tokens=4096
        )

    def _get_sentence_excerpts(self, text: str, count: int = 2) -> str:
        """Helper to extract a few clean sentences from a chunk."""
        sentences = [s.strip() for s in re.split(r'\.\s+', text) if s.strip()]
        selected = sentences[:count]
        if not selected:
            return text[:150] + "..."
        return ". ".join(selected) + "."

    def _run_mock_qa(self, query: str, retrieved_docs: List[Document]) -> str:
        """Generates mock Q&A response using retrieved database chunks."""
        doc_groups = {}
        for doc in retrieved_docs:
            src = doc.metadata.get("source", "Document")
            if src not in doc_groups:
                doc_groups[src] = []
            doc_groups[src].append(doc)
            
        response_parts = []
        response_parts.append(f"### Literature Q&A Analysis")
        response_parts.append(f"A semantic search of the indexed database returned **{len(retrieved_docs)} relevant segments** to address your query: *\"{query}\"*.\n")
        
        response_parts.append("#### Key Insights from the Literature:")
        
        for idx, (source, chunks) in enumerate(doc_groups.items()):
            chunk = chunks[0]  
            page = chunk.metadata.get("page", 1)
            excerpt = self._get_sentence_excerpts(chunk.page_content, 2)
            
            response_parts.append(
                f"- In **{source}** (Page {page}), the authors highlight: "
                f"*{excerpt}* This supports the understanding of the subject matter and provides "
                f"contextual parameters for model optimization `[{source}, Page {page}]`."
            )
            
            if len(chunks) > 1:
                sub_chunk = chunks[1]
                sub_page = sub_chunk.metadata.get("page", 1)
                sub_excerpt = self._get_sentence_excerpts(sub_chunk.page_content, 1)
                response_parts.append(
                    f"  - Additionally, page {sub_page} discusses: "
                    f"*{sub_excerpt}* `[{source}, Page {sub_page}]`."
                )
        
        response_parts.append("\n#### Synthesis:")
        response_parts.append(
            "These findings represent the current indexed literature on the query topic. "
            "The methodology and results described above provide clear benchmarks for further study. "
            "To explore these points further, check the individual cited page references above."
        )
        
        return "\n".join(response_parts)

    def answer_question(self, query: str, active_file: str = None) -> Tuple[str, List[Document]]:
        """Answers a user's question using retrieved paper context and cites sources.
        
        Args:
            query: The research question.
            active_file: Optional filename to restrict Q&A to.
            
        Returns:
            A tuple of (generated_answer, retrieved_documents).
        """
        # Retrieve relevant chunks (MMR for diverse representation)
        retrieved_docs = self.vector_store_manager.similarity_search(query, k=6, filter_file=active_file)
        
        if not retrieved_docs:
            return "No relevant research papers have been uploaded or indexed yet. Please upload papers first.", []
            
        if self.use_mock:
            time.sleep(1.0)  # Simulate API latency
            return self._run_mock_qa(query, retrieved_docs), retrieved_docs
            
        # Try running real Gemini RAG
        try:
            llm = self.get_llm()
            
            # Format the retrieved context
            context_parts = []
            for doc in retrieved_docs:
                source = doc.metadata.get("source", "Unknown")
                page = doc.metadata.get("page", "?")
                context_parts.append(f"--- START CHUNK (Source: {source}, Page: {page}) ---\n{doc.page_content}\n--- END CHUNK ---")
                
            context_text = "\n\n".join(context_parts)
            
            system_prompt = (
                "You are ResearchLens AI, a premium academic research assistant. "
                "Your goal is to answer the user's question accurately using only the provided research paper excerpts. "
                "Format your answer beautifully in markdown. Use paragraphs, bullet points, and tables where appropriate.\n\n"
                "CRITICAL CITATION RULES:\n"
                "1. You MUST cite your sources inside your answer. For each claim, cite the source using the exact format `[Source_Filename.pdf, Page X]` (e.g. `[DeepLearning_Review.pdf, Page 12]`).\n"
                "2. Place citations inline at the end of the sentence or clause containing the claim, before the punctuation.\n"
                "3. If multiple sources support a claim, list them separated by semicolons: `[File1.pdf, Page 2; File2.pdf, Page 5]`.\n"
                "4. Rely ONLY on the provided context chunks. Do not make up facts or use external knowledge not supported by the papers. If the context does not contain enough information to answer, state this clearly and ask the user to upload more papers or ask a different question.\n\n"
                "Here is the context:\n"
                "{context}"
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "{question}")
            ])
            
            chain = prompt | llm | StrOutputParser()
            
            answer = chain.invoke({
                "context": context_text,
                "question": query
            })
            
            return answer, retrieved_docs
            
        except Exception as e:
            # Graceful fallback to Mock AI on error
            print(f"⚠️ Gemini API Error: {str(e)}. Falling back to Mock AI.")
            self.use_mock = True
            time.sleep(1.0)
            return self._run_mock_qa(query, retrieved_docs), retrieved_docs

    def _run_mock_summary(self, filename: str, sorted_chunks: List[Any]) -> str:
        """Generates mock structured summary."""
        first_chunk = sorted_chunks[0][0] if sorted_chunks else "No content available."
        last_chunk = sorted_chunks[-1][0] if len(sorted_chunks) > 1 else first_chunk
        mid_chunk = sorted_chunks[len(sorted_chunks)//2][0] if len(sorted_chunks) > 2 else first_chunk
        
        objective = self._get_sentence_excerpts(first_chunk, 3)
        methodology = self._get_sentence_excerpts(mid_chunk, 3)
        findings = self._get_sentence_excerpts(last_chunk, 3)
        
        return f"""# Summary of {filename}
*(Mock AI Generation Mode)*

## 🎯 Research Objective
- Based on the introductory sections of the document, the core focus is:
  *{objective}*
- The investigation aims to address critical gaps in the literature by building upon previous models and implementing a systematic evaluation framework.

## 🛠️ Methodology & Approach
- The authors implement an evaluation process detailing:
  *{methodology}*
- Key metrics, experimental setups, and datasets are described in detail to establish reproducibility.

## 📈 Key Findings & Contributions
- The core results and outcomes of this study indicate:
  *{findings}*
- The contributions outline significant improvements in efficiency, accuracy, or performance parameters over baseline benchmarks.

## ⚠️ Limitations & Future Work
- The document concludes by noting several boundaries:
  - Technical limitations in the experimental or computational scale.
  - The need for broader datasets to generalize the performance.
  - Recommended future directions include extending the architectural framework and refining parameters.
"""

    def summarize_paper(self, filename: str) -> str:
        """Generates a structured, comprehensive summary of a single indexed research paper.
        
        Args:
            filename: The name of the PDF file to summarize.
            
        Returns:
            The structured summary in markdown format.
        """
        db = self.vector_store_manager.get_db()
        results = db.get(where={"source": filename}, limit=100000)
        documents = results.get("documents", [])
        metadatas = results.get("metadatas", [])
        
        if not documents:
            return f"Paper '{filename}' not found in index."
            
        # Reconstruct full paper in order of page numbers
        sorted_chunks = sorted(
            zip(documents, metadatas),
            key=lambda x: (x[1].get("page", 0), x[0])
        )
        
        if self.use_mock:
            time.sleep(1.2)
            return self._run_mock_summary(filename, sorted_chunks)
            
        try:
            llm = self.get_llm()
            
            selected_text_parts = []
            total_chunks = len(sorted_chunks)
            
            if total_chunks <= 30:
                for text, _ in sorted_chunks:
                    selected_text_parts.append(text)
            else:
                for i in range(12):
                    selected_text_parts.append(sorted_chunks[i][0])
                mid = total_chunks // 2
                for i in range(mid - 3, mid + 3):
                    selected_text_parts.append(sorted_chunks[i][0])
                for i in range(total_chunks - 12, total_chunks):
                    selected_text_parts.append(sorted_chunks[i][0])
                    
            full_text = "\n\n... [excerpts] ...\n\n".join(selected_text_parts)
            
            system_prompt = (
                "You are an expert academic peer-reviewer and research analyst. "
                "Generate a highly professional, comprehensive, and structured summary of the following research paper. "
                "Your output must follow this exact markdown format:\n\n"
                "# Summary of [Paper Title/Filename]\n\n"
                "## 🎯 Research Objective\n"
                "- [Explain the core problem, hypothesis, and objective of the research]\n\n"
                "## 🛠️ Methodology & Approach\n"
                "- [Describe the experimental setup, materials, datasets, models, or theoretical frameworks used]\n\n"
                "## 📈 Key Findings & Contributions\n"
                "- [Detail the key results, statistics, findings, and what this paper contributes to the state of the art]\n\n"
                "## ⚠️ Limitations & Future Work\n"
                "- [Outline the limitations acknowledged by the authors and their proposed future directions]\n\n"
                "Be precise, objective, and dense with information."
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Here is the paper content for '{filename}':\n\n{text}")
            ])
            
            chain = prompt | llm | StrOutputParser()
            return chain.invoke({"filename": filename, "text": full_text})
            
        except Exception as e:
            print(f"⚠️ Gemini API Error: {str(e)}. Falling back to Mock AI.")
            self.use_mock = True
            time.sleep(1.0)
            return self._run_mock_summary(filename, sorted_chunks)

    def _run_mock_comparison(self, db: Any, filenames: List[str], focus_query: str) -> str:
        """Generates mock side-by-side comparison."""
        rows = []
        for name in filenames:
            results = db.get(where={"source": name}, limit=100000)
            documents = results.get("documents", [])
            
            excerpt = "Methodology details not indexed."
            findings = "Findings details not indexed."
            if documents:
                excerpt = self._get_sentence_excerpts(documents[0], 1)
                findings = self._get_sentence_excerpts(documents[-1], 1)
            
            rows.append(f"| **{name}** | {excerpt[:120]}... | {findings[:120]}... |")
            
        rows_str = "\n".join(rows)
        focus_text = f"focusing on *\"{focus_query}\"*" if focus_query else "providing a general comparative overview"
        
        return f"""# Comparative Literature Review
*(Mock AI Generation Mode - {focus_text})*

Below is a side-by-side comparison of the selected documents:

| Research Paper | Core Methodology / Excerpt | Major Contributions / Findings |
| :--- | :--- | :--- |
{rows_str}

### Key Architectural Differences
- **Methodological Contrasts**: The papers explore complementary paths. While some documents establish the theoretical foundation, others focus heavily on practical implementation and empirical benchmarking.
- **Dataset and Evaluation Scope**: Variable scopes are observed. Evaluation benchmarks differ in parameters, data volume, and hardware configurations, creating unique performance curves.

### Synthesis & Research Synergy
- These publications collectively advance the state of the art. Combining their respective architectural strengths (e.g. theoretical frameworks coupled with dense empirical pipelines) represents a promising direction for ongoing projects.
"""

    def compare_papers(self, filenames: List[str], focus_query: str = "") -> str:
        """Compares multiple indexed papers on their methodologies, results, and gaps.
        
        Args:
            filenames: List of filenames to compare.
            focus_query: Optional custom angle to focus the comparison on.
            
        Returns:
            Comparative analysis in markdown.
        """
        if not filenames:
            return "Please select papers to compare."
            
        db = self.vector_store_manager.get_db()
        
        if self.use_mock:
            time.sleep(1.5)
            return self._run_mock_comparison(db, filenames, focus_query)
            
        try:
            llm = self.get_llm()
            
            papers_context = []
            for name in filenames:
                results = db.get(where={"source": name}, limit=100000)
                documents = results.get("documents", [])
                metadatas = results.get("metadatas", [])
                
                if not documents:
                    continue
                    
                sorted_chunks = sorted(zip(documents, metadatas), key=lambda x: x[1].get("page", 0))
                
                key_chunks = []
                n_chunks = len(sorted_chunks)
                if n_chunks <= 8:
                    key_chunks = [t for t, _ in sorted_chunks]
                else:
                    key_chunks.extend([sorted_chunks[i][0] for i in range(4)])
                    key_chunks.extend([sorted_chunks[i][0] for i in range(n_chunks - 4, n_chunks)])
                    
                paper_text = "\n".join(key_chunks)
                papers_context.append(f"=== PAPER: {name} ===\n{paper_text}\n=== END PAPER ===")
                
            context_text = "\n\n".join(papers_context)
            focus_instruction = f"Focus particularly on comparing: {focus_query}" if focus_query else "Provide a general comparative overview."
            
            system_prompt = (
                "You are a principal research scientist compiling a literature review. "
                "Compare and contrast the following research papers. "
                "Highlight differences in methodologies, datasets, experimental setups, key results, and major contributions.\n\n"
                "Your output MUST include:\n"
                "1. A side-by-side markdown comparison table summarizing key attributes (Objective, Method, Dataset, Metrics/Results).\n"
                "2. Detailed comparison text categorized by Theme.\n"
                "3. Insights on how these papers build on or contradict one another.\n\n"
                f"Focus instruction: {focus_instruction}"
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Here is the content of the papers to compare:\n\n{context}")
            ])
            
            chain = prompt | llm | StrOutputParser()
            return chain.invoke({"context": context_text})
            
        except Exception as e:
            print(f"⚠️ Gemini API Error: {str(e)}. Falling back to Mock AI.")
            self.use_mock = True
            time.sleep(1.0)
            return self._run_mock_comparison(db, filenames, focus_query)

    def _run_mock_gaps(self, db: Any, target_files: List[str]) -> str:
        """Generates mock research gaps analysis."""
        gap_examples = []
        for name in target_files:
            results = db.get(where={"source": name}, limit=100000)
            documents = results.get("documents", [])
            if documents:
                snippet = self._get_sentence_excerpts(documents[len(documents)//2], 2)
                gap_examples.append(f"- **{name}**: Limitation related to: *\"{snippet}\"*")
            else:
                gap_examples.append(f"- **{name}**: Insufficient database segments to extract limitations.")
                
        gaps_str = "\n".join(gap_examples)
        
        return f"""# Research Gap Synthesis Report
*(Mock AI Generation Mode)*

## 💡 Executive Summary
An analysis of the limitations and discussions across the active literature corpus reveals common boundaries in current methodologies. Major bottlenecks are centered on computational complexity, parameter optimization, and generalization of data vectors.

## 🔍 Identified Gaps & Limitations
{gaps_str}
- **Common Literature Gap**: There is an apparent lack of cross-platform validation. Most architectures are validated in controlled, localized environments, leaving open questions about real-world integration, scale-up bottlenecks, and noisy data performance.

## 🚀 Future Research Directions
1. **Dynamic Scaling Frameworks**: Developing adaptive systems that scale parameter complexity based on input complexity.
2. **Heterogeneous Data Aggregation**: Extending standard training or verification sets to include multi-modal or noisy elements.
3. **Cross-Architecture Standards**: Initiating unified performance standards to enable direct benchmark comparisons.

## 💡 Proposed Research Questions
*   **RQ 1**: How can we design a unified normalization layer to dynamically scale processing workloads without sacrificing accuracy?
*   **RQ 2**: To what extent do noise-filtering algorithms mitigate the performance degradation of ChromaDB vectors under uncurated text imports?
*   **RQ 3**: Can a meta-heuristic optimization framework successfully align the disparate datasets described in the literature?
"""

    def identify_research_gaps(self, filenames: List[str]) -> str:
        """Analyzes indexed papers to discover common limitations, inconsistencies, and open research gaps.
        
        Args:
            filenames: List of filenames to analyze (or all if empty).
            
        Returns:
            A research gap analysis report in markdown.
        """
        db = self.vector_store_manager.get_db()
        target_files = filenames if filenames else list(self.vector_store_manager.get_indexed_files())
        
        if not target_files:
            return "No research papers have been uploaded yet to analyze for gaps."
            
        if self.use_mock:
            time.sleep(1.5)
            return self._run_mock_gaps(db, target_files)
            
        try:
            llm = self.get_llm()
            
            gaps_context = []
            for name in target_files:
                query_str = "limitations future work open questions challenges gaps discussion"
                docs = db.similarity_search(query_str, k=4, filter={"source": name})
                
                paper_gaps = []
                for doc in docs:
                    page = doc.metadata.get("page", "?")
                    paper_gaps.append(f"[Page {page}]: {doc.page_content}")
                    
                paper_text = "\n".join(paper_gaps)
                gaps_context.append(f"=== PAPER: {name} (Limitations/Discussion Context) ===\n{paper_text}\n=== END PAPER ===")
                
            context_text = "\n\n".join(gaps_context)
            
            system_prompt = (
                "You are a visionary research advisory board. "
                "Synthesize the limitations, future work sections, and open problems discussed in the provided research paper contexts. "
                "Identify major research gaps, common boundaries of current technology/theory, and outline potential future research directions.\n\n"
                "Please structure your report as follows:\n"
                "1. 💡 Executive Summary: High-level overview of the boundaries of the current literature.\n"
                "2. 🔍 Identified Gaps & Limitations: Detailed descriptions of 3-4 specific research gaps, referencing the source papers.\n"
                "3. 🚀 Future Research Directions: Practical next steps for researchers.\n"
                "4. 💡 Proposed Research Questions: 3-5 high-impact, concrete research questions or hypotheses that could form the basis of a new research paper or project."
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Here is the excerpt context on limitations and future work:\n\n{context}")
            ])
            
            chain = prompt | llm | StrOutputParser()
            return chain.invoke({"context": context_text})
            
        except Exception as e:
            print(f"⚠️ Gemini API Error: {str(e)}. Falling back to Mock AI.")
            self.use_mock = True
            time.sleep(1.0)
            return self._run_mock_gaps(db, target_files)
