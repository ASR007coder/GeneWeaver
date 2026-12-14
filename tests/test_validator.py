# tests/test_validator.py
from src.validator import validate_fasta_file
import os

def test_validate_fasta_file(tmp_path):
    # 1. Test valid file
    valid_file = tmp_path / "valid.fasta"
    valid_file.write_text(">Header\nACGTACGT")
    is_valid, msg = validate_fasta_file(str(valid_file))
    assert is_valid is True
    
    # 2. Test invalid file (no >)
    invalid_file = tmp_path / "invalid.fasta"
    invalid_file.write_text("ACGTACGT")
    is_valid, msg = validate_fasta_file(str(invalid_file))
    assert is_valid is False
    assert "Invalid FASTA format" in msg
    
    # 3. Test missing file
    is_valid, msg = validate_fasta_file("does_not_exist.fasta")
    assert is_valid is False
    assert "File does not exist" in msg