
import pytest
from numba import cuda

from backend.alignment.dna_encoding import encode_dna
from backend.alignment.cpu_alignment import compare_dna
from backend.alignment.gpu_alignment import compare_dna_gpu


def test_dna_encoding():
    assert encode_dna("ATGC").tolist() == [0, 1, 2, 3]


def test_cpu_alignment():
    results = compare_dna(
        target="ATGC",
        genome="AATGCTATGC",
        max_mismatches=0,
    )

    assert len(results) == 2
    assert results[0]["position"] == 1
    assert results[1]["position"] == 6


@pytest.mark.skipif(not cuda.is_available(), reason="CUDA unavailable")
def test_gpu_alignment():
    counts = compare_dna_gpu(
        genome_sequence="ATGC",
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert counts.tolist() == [0]


def test_target_longer_than_genome():
    results = compare_dna(
        target="ATGCG",
        genome="ATGC",
    )

    assert results == []


def test_mismatch_threshold():
    results = compare_dna(
        target="ATGC",
        genome="ATCC",
        max_mismatches=1,
    )

    assert len(results) == 1
    assert results[0]["mismatches"] == 1
