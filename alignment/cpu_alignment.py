
def find_matches(
    reference_sequence: str,
    query_sequence: str,
    max_mismatches: int = 0
) -> list[tuple[int, int]]:
    """
    Find query sequences inside a reference sequence.

    Returns:
        List of (zero_based_position, mismatch_count).
    """
    if not isinstance(reference_sequence, str):
        raise TypeError("Reference sequence must be a string")

    if not isinstance(query_sequence, str):
        raise TypeError("Query sequence must be a string")

    if not isinstance(max_mismatches, int) or isinstance(max_mismatches, bool):
        raise TypeError("Maximum mismatches must be an integer")

    if max_mismatches < 0:
        raise ValueError("Maximum mismatches cannot be negative")

    reference_sequence = reference_sequence.upper()
    query_sequence = query_sequence.upper()

    valid_bases = {"A", "T", "C", "G"}

    if not set(reference_sequence).issubset(valid_bases):
        raise ValueError("Reference sequence contains invalid DNA bases")

    if not set(query_sequence).issubset(valid_bases):
        raise ValueError("Query sequence contains invalid DNA bases")

    results = []
    query_length = len(query_sequence)

    if query_length == 0 or query_length > len(reference_sequence):
        return results

    for position in range(len(reference_sequence) - query_length + 1):
        window = reference_sequence[position:position + query_length]

        mismatches = sum(
            a != b for a, b in zip(window, query_sequence)
        )

        if mismatches <= max_mismatches:
            results.append((position, mismatches))

    return results
