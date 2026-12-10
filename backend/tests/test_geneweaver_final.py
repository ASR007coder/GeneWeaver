
"""Basic integration tests for GeneWeaver DNA alignment."""

import pytest
from numba import cuda

from backend.alignment.dna_encoding import encode_dna
from backend.alignment.cpu_alignment import compare_dna
from backend.alignment.gpu_alignment import compare_dna_gpu


def test_dna_encoding_maps_bases_to_expected_values():
    """A=0, T=1, G=2, and C=3."""
    encoded = encode_dna("ATGC")
    assert encoded.tolist() == [0, 1, 2, 3]


def test_dna_encoding_accepts_lowercase_input():
    """Lowercase DNA should be normalized by the encoder."""
    encoded = encode_dna("atgc")
    assert encoded.tolist() == [0, 1, 2, 3]


def test_cpu_alignment_finds_all_exact_matches():
    results = compare_dna(
        target="ATGC",
        genome="AATGCTATGC",
        max_mismatches=0,
    )

    assert len(results) == 2
    assert [item["position"] for item in results] == [1, 6]
    assert all(item["mismatches"] == 0 for item in results)


def test_cpu_alignment_accepts_one_mismatch():
    results = compare_dna(
        target="ATGC",
        genome="ATCC",
        max_mismatches=1,
    )

    assert len(results) == 1
    assert results[0]["mismatches"] == 1


def test_cpu_alignment_rejects_match_above_threshold():
    results = compare_dna(
        target="ATGC",
        genome="ATCC",
        max_mismatches=0,
    )

    assert results == []


def test_target_longer_than_genome_returns_no_matches():
    results = compare_dna(
        target="ATGCG",
        genome="ATGC",
        max_mismatches=0,
    )

    assert results == []


def test_cpu_alignment_preserves_chromosome_and_start_position():
    results = compare_dna(
        target="ATGC",
        genome="AATGC",
        chromosome="chr7",
        start_position=100,
        max_mismatches=0,
    )

    assert len(results) == 1
    assert results[0]["chromosome"] == "chr7"
    assert results[0]["position"] == 101


@pytest.mark.skipif(not cuda.is_available(), reason="CUDA is not available")
def test_gpu_alignment_finds_exact_match():
    counts = compare_dna_gpu(
        genome_sequence="AATGC",
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert counts.tolist() == [0, 0]


@pytest.mark.skipif(not cuda.is_available(), reason="CUDA is not available")
def test_gpu_and_cpu_match_counts_are_consistent():
    genome = "AATGCTATGC"
    target = "ATGC"

    cpu_results = compare_dna(
        target=target,
        genome=genome,
        max_mismatches=1,
    )
    gpu_counts = compare_dna_gpu(
        genome_sequence=genome,
        target_sequence=target,
        max_mismatches=1,
    )

    cpu_counts = [
        sum(a != b for a, b in zip(target, genome[i:i + len(target)]))
        for i in range(len(genome) - len(target) + 1)
    ]

    assert gpu_counts.tolist() == cpu_counts
    assert len(cpu_results) == sum(count <= 1 for count in cpu_counts)
