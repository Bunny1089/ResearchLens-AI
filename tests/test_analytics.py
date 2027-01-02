import os
import json
import pytest
from backend.src.analytics import AnalyticsTracker

@pytest.fixture
def temp_analytics_file(tmp_path):
    f_path = tmp_path / "analytics.json"
    import backend.src.analytics as analytics_mod
    old_path = analytics_mod.ANALYTICS_FILE
    analytics_mod.ANALYTICS_FILE = str(f_path)
    yield f_path
    analytics_mod.ANALYTICS_FILE = old_path

def test_initialize_file(temp_analytics_file):
    tracker = AnalyticsTracker()
    assert temp_analytics_file.exists()
    data = tracker.get_metrics()
    assert data["uploads"] == []
    assert data["queries"] == []
    assert data["system_metrics"]["total_papers_indexed"] == 0

def test_log_upload(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_upload("paper1.pdf", 10, 50, 1.5)
    data = tracker.get_metrics()
    assert len(data["uploads"]) == 1
    assert data["uploads"][0]["filename"] == "paper1.pdf"
    assert data["system_metrics"]["total_papers_indexed"] == 1
    assert data["system_metrics"]["total_chunks_indexed"] == 50
    assert data["system_metrics"]["average_ingest_latency"] == 1.5

    # Test duplicate upload replacement
    tracker.log_upload("paper1.pdf", 12, 60, 2.0)
    data = tracker.get_metrics()
    assert len(data["uploads"]) == 1
    assert data["uploads"][0]["chunk_count"] == 60
    assert data["system_metrics"]["total_papers_indexed"] == 1
    assert data["system_metrics"]["total_chunks_indexed"] == 60
    assert data["system_metrics"]["average_ingest_latency"] == 2.0

def test_log_query(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_query("What is AI?", 3, 0.5)
    data = tracker.get_metrics()
    assert len(data["queries"]) == 1
    assert data["queries"][0]["query"] == "What is AI?"
    assert data["system_metrics"]["total_queries_served"] == 1
    assert data["system_metrics"]["average_query_latency"] == 0.5

    tracker.log_query("How does LLM work?", 2, 1.0)
    data = tracker.get_metrics()
    assert len(data["queries"]) == 2
    assert data["system_metrics"]["total_queries_served"] == 2
    assert data["system_metrics"]["average_query_latency"] == 0.75

def test_max_queries_limit(temp_analytics_file):
    tracker = AnalyticsTracker()
    for i in range(205):
        tracker.log_query(f"query {i}", 1, 0.1)
    data = tracker.get_metrics()
    assert len(data["queries"]) == 200
    assert data["queries"][0]["query"] == "query 5"
    assert data["queries"][-1]["query"] == "query 204"

def test_remove_paper_metrics(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_upload("paper1.pdf", 10, 50, 1.0)
    tracker.log_upload("paper2.pdf", 5, 20, 2.0)
    
    tracker.remove_paper_metrics("paper1.pdf")
    data = tracker.get_metrics()
    assert len(data["uploads"]) == 1
    assert data["uploads"][0]["filename"] == "paper2.pdf"
    assert data["system_metrics"]["total_papers_indexed"] == 1
    assert data["system_metrics"]["total_chunks_indexed"] == 20
    assert data["system_metrics"]["average_ingest_latency"] == 2.0

def test_remove_nonexistent_paper_metrics(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_upload("paper1.pdf", 10, 50, 1.0)
    tracker.remove_paper_metrics("nonexistent.pdf")
    data = tracker.get_metrics()
    assert len(data["uploads"]) == 1
    assert data["system_metrics"]["total_papers_indexed"] == 1

def test_empty_uploads_average_latency(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_upload("paper1.pdf", 10, 50, 1.0)
    tracker.remove_paper_metrics("paper1.pdf")
    data = tracker.get_metrics()
    assert data["uploads"] == []
    assert data["system_metrics"]["total_papers_indexed"] == 0
    assert data["system_metrics"]["total_chunks_indexed"] == 0
    assert data["system_metrics"]["average_ingest_latency"] == 0.0

def test_save_exception_handling(temp_analytics_file, monkeypatch):
    tracker = AnalyticsTracker()
    def mock_open(*args, **kwargs):
        raise OSError("Disk full")
    monkeypatch.setattr("builtins.open", mock_open)
    tracker.log_upload("paper1.pdf", 10, 50, 1.0)

def test_clear_analytics(temp_analytics_file):
    tracker = AnalyticsTracker()
    tracker.log_upload("paper1.pdf", 10, 50, 1.0)
    tracker.log_query("test query", 1, 0.5)
    
    tracker.clear_analytics()
    data = tracker.get_metrics()
    assert data["uploads"] == []
    assert data["queries"] == []
    assert data["system_metrics"]["total_papers_indexed"] == 0
    assert data["system_metrics"]["total_chunks_indexed"] == 0
    assert data["system_metrics"]["total_queries_served"] == 0

def test_load_corrupted_file(temp_analytics_file):
    with open(temp_analytics_file, "w") as f:
        f.write("corrupted json content")
    tracker = AnalyticsTracker()
    data = tracker.get_metrics()
    assert data["uploads"] == []
    assert data["queries"] == []
    assert data["system_metrics"]["total_papers_indexed"] == 0
