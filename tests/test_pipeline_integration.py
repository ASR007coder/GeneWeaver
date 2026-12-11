# tests/test_pipeline_integration.py
from src.pipeline import run_full_pipeline
import os

def test_full_pipeline_integration():
    test_guide = "ACGTACGTACGTACGTACGT"
    
    if os.path.exists("config.json"):
        # Run a fast slice of 50,000 bases so the test is quick
        results = run_full_pipeline(test_guide, slice_limit=50000)
        
        assert results is not None
        # Check the NEW keys we added today
        assert "guide_rna" in results
        assert "total_chunks_processed" in results
        assert "total_off_targets_found" in results
        assert "off_target_details" in results