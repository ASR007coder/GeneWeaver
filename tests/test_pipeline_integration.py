# tests/test_pipeline_integration.py
from src.pipeline import run_full_pipeline
import os

def test_full_pipeline_integration():
    test_guide = "ACGTACGTACGTACGTACGT"
    
    if os.path.exists("config.json"):
        # Only pass ONE argument now
        results = run_full_pipeline(test_guide)
        
        assert results is not None
        assert "chunks" in results
        assert "off_targets" in results