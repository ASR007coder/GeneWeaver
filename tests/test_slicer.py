# tests/test_slicer.py
from src.slicer import slice_sequence

def test_valid_slice():
    seq = "ACGTACGTACGT"
    sliced = slice_sequence(seq, 2, 6)
    assert sliced == "GTAC"

def test_invalid_range():
    seq = "ACGT"
    try:
        slice_sequence(seq, 2, 10) # End is out of bounds
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Invalid slice range" in str(e)