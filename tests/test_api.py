# tests/test_api.py
from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "GeneWeaver API is running"}

def test_run_pipeline_endpoint():
    payload = {
        "guide_rna": "ACGTACGTACGTACGTACGT",
        "slice_limit": 20000
    }
    response = client.post("/run-pipeline", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "total_chunks_processed" in data["data"]

def test_generate_summary_endpoint():
    payload = {
        "guide_rna": "ACGTACGTACGTACGTACGT",
        "slice_limit": 20000
    }
    response = client.post("/generate-summary", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["summary_file"] == "analysis_summary.md"