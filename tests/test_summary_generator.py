# tests/test_summary_generator.py
import os
from src.summary_generator import generate_markdown_summary

def test_generate_markdown_summary(tmp_path):
    dummy_results = {
        "guide_rna": "ACGTACGTACGTACGTACGT",
        "total_chunks_processed": 100,
        "total_off_targets_found": 1,
        "off_target_details": [
            {"chunk_id": 5, "sequence": "ACGTACGTACGTACGTACGA", "mismatches": 1}
        ]
    }
    output_file = tmp_path / "summary.md"
    
    filepath = generate_markdown_summary(dummy_results, str(output_file))
    
    assert filepath is not None
    assert os.path.exists(output_file)
    
    content = output_file.read_text(encoding="utf-8")
    assert "GeneWeaver Analysis Summary" in content
    assert "ACGTACGTACGTACGTACGT" in content
    assert "Chunk ID" in content