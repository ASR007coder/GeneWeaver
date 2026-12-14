# tests/test_report_generator.py
from src.report_generator import generate_csv_report
import os

def test_generate_csv_report():
    test_data = [
        {"chunk_id": 1, "sequence": "ACGT", "mismatches": 0},
    ]
    output_file = "test_export.csv"
    
    # Run the function
    filepath = generate_csv_report(test_data, output_file)
    
    # Check that the file was actually created
    assert filepath is not None
    assert os.path.exists(output_file)
    
    # Clean up the test file afterwards
    if os.path.exists(output_file):
        os.remove(output_file)