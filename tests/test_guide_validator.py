# tests/test_guide_validator.py
from src.guide_validator import validate_guide_rna

def test_valid_guide():
    is_valid, msg = validate_guide_rna("ACGTACGTACGTACGTACGT")
    assert is_valid is True
    assert msg == "Guide RNA is valid."

def test_invalid_length():
    is_valid, msg = validate_guide_rna("ACGT")
    assert is_valid is False
    assert "exactly 20 bases long" in msg

def test_invalid_characters():
    is_valid, msg = validate_guide_rna("ACGTACGTACGTACGTACXT")
    assert is_valid is False
    assert "Invalid character 'X'" in msg