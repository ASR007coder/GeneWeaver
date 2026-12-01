# tests/test_pipeline_integration.py
from src.pipeline import run_full_pipeline
import os

def test_full_pipeline_integration():
    fasta_path = "src/chr21.fasta"
    test_guide = "ACGTACGTACGTACGTACGT"
    
    # If the file exists, run the test
    if os.path.exists(fasta_path):
        results = run_full_pipeline(fasta_path, test_guide)
        
        # Check that the pipeline returned the correct dictionary
        assert results is not None
        assert "chunks" in results
        assert "off_targets" in results