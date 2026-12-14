# src/guide_validator.py

def validate_guide_rna(guide_rna, expected_length=20):
    """
    Validates the guide RNA sequence before processing.
    Checks for length and valid DNA bases (A, C, G, T).
    """
    # 1. Check if it's a string
    if not isinstance(guide_rna, str):
        return False, "Guide RNA must be a string."

    # 2. Check length
    if len(guide_rna) != expected_length:
        return False, f"Guide RNA must be exactly {expected_length} bases long. Got {len(guide_rna)}."

    # 3. Check for valid characters
    valid_bases = set("ACGT")
    guide_rna = guide_rna.upper()
    
    for base in guide_rna:
        if base not in valid_bases:
            return False, f"Invalid character '{base}' found. Only A, C, G, T are allowed."

    return True, "Guide RNA is valid."

if __name__ == "__main__":
    # Quick test
    print(validate_guide_rna("ACGTACGTACGTACGTACGT")) # Should pass
    print(validate_guide_rna("ACGT"))                 # Should fail (too short)
    print(validate_guide_rna("ACGTX"))                # Should fail (invalid char)