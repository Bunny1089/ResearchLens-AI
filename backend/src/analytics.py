import os
import json
import time
from typing import List, Dict, Any
from backend.src.config import ANALYTICS_FILE

class AnalyticsTracker:
    """Manages storage and reporting of application performance and usage metrics."""
    
    def __init__(self):
        self.file_path = ANALYTICS_FILE
        self._initialize_file()

    def _initialize_file(self):
        """Creates the analytics storage file if it does not exist."""
        if not os.path.exists(self.file_path):
            initial_data = {
                "uploads": [],
                "queries": [],
                "system_metrics": {
                    "total_papers_indexed": 0,
                    "total_chunks_indexed": 0,
                    "total_queries_served": 0,
                    "average_query_latency": 0.0,
                    "average_ingest_latency": 0.0
                }
            }
            self._save(initial_data)

    def _load(self) -> Dict[str, Any]:
        """Loads analytics data from file."""
        try:
            with open(self.file_path, "r") as f:
                return json.load(f)
        except Exception:
            return {
                "uploads": [],
                "queries": [],
                "system_metrics": {
                    "total_papers_indexed": 0,
                    "total_chunks_indexed": 0,
                    "total_queries_served": 0,
                    "average_query_latency": 0.0,
                    "average_ingest_latency": 0.0
                }
            }

    def _save(self, data: Dict[str, Any]):
        """Saves analytics data to file."""
        try:
            with open(self.file_path, "w") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving analytics: {str(e)}")

    def log_upload(self, filename: str, page_count: int, chunk_count: int, duration_seconds: float):
        """Logs an ingestion event for a paper.
        
        Args:
            filename: Name of the PDF.
            page_count: Total pages parsed.
            chunk_count: Total text chunks created.
            duration_seconds: Time taken to parse, clean, embed, and index.
        """
        data = self._load()
        
        existing = next((item for item in data["uploads"] if item["filename"] == filename), None)
        if existing:
            data["system_metrics"]["total_papers_indexed"] -= 1
            data["system_metrics"]["total_chunks_indexed"] -= existing["chunk_count"]
            data["uploads"].remove(existing)

        upload_entry = {
            "filename": filename,
            "page_count": page_count,
            "chunk_count": chunk_count,
            "ingest_time_seconds": duration_seconds,
            "timestamp": time.time()
        }
        
        data["uploads"].append(upload_entry)
        
        uploads = data["uploads"]
        data["system_metrics"]["total_papers_indexed"] = len(uploads)
        data["system_metrics"]["total_chunks_indexed"] = sum(item["chunk_count"] for item in uploads)
        data["system_metrics"]["average_ingest_latency"] = sum(item["ingest_time_seconds"] for item in uploads) / len(uploads) if uploads else 0.0
        
        self._save(data)

    def log_query(self, query_text: str, citation_count: int, latency_seconds: float):
        """Logs a user query event.
        
        Args:
            query_text: The user's query.
            citation_count: Number of sources cited in the response.
            latency_seconds: Processing duration.
        """
        data = self._load()
        
        query_entry = {
            "query": query_text,
            "citation_count": citation_count,
            "latency_seconds": latency_seconds,
            "timestamp": time.time()
        }
        
        data["queries"].append(query_entry)
        
        if len(data["queries"]) > 200:
            data["queries"].pop(0)
            
        queries = data["queries"]
        data["system_metrics"]["total_queries_served"] += 1
        data["system_metrics"]["average_query_latency"] = sum(item["latency_seconds"] for item in queries) / len(queries) if queries else 0.0
        
        self._save(data)

    def get_metrics(self) -> Dict[str, Any]:
        """Returns the global system metrics and statistics."""
        return self._load()

    def clear_analytics(self):
        """Resets all metrics and logs."""
        initial_data = {
            "uploads": [],
            "queries": [],
            "system_metrics": {
                "total_papers_indexed": 0,
                "total_chunks_indexed": 0,
                "total_queries_served": 0,
                "average_query_latency": 0.0,
                "average_ingest_latency": 0.0
            }
        }
        self._save(initial_data)
        
    def remove_paper_metrics(self, filename: str):
        """Removes metrics for a specific paper when deleted from vector store."""
        data = self._load()
        existing = next((item for item in data["uploads"] if item["filename"] == filename), None)
        if existing:
            data["uploads"].remove(existing)
            uploads = data["uploads"]
            data["system_metrics"]["total_papers_indexed"] = len(uploads)
            data["system_metrics"]["total_chunks_indexed"] = sum(item["chunk_count"] for item in uploads)
            data["system_metrics"]["average_ingest_latency"] = sum(item["ingest_time_seconds"] for item in uploads) / len(uploads) if uploads else 0.0
            self._save(data)
