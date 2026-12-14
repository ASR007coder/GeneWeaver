# src/slicer.py

def slice_sequence(sequence, start_pos, end_pos):
    """
    Extracts a specific region of the DNA sequence.
    Uses 0-based indexing for Python compatibility.
    """
    if start_pos < 0 or end_pos > len(sequence):
        raise ValueError(f"Invalid slice range: start={start_pos}, end={end_pos}, length={len(sequence)}")
        
    if start_pos >= end_pos:
        raise ValueError("Start position must be less than end position.")
        
    return sequence[start_pos:end_pos]

if __name__ == "__main__":
    # Quick test
    test_seq = "ACGTACGTACGT"
    print(slice_sequence(test_seq, 0, 4))  # Should print "ACGT"