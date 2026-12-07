
import numpy as np
import pytest
from numba import cuda

from backend.alignment.dna_encoding import encode_dna
from backend.alignment.cpu_alignment import compare_dna, process_chunk_cpu
from backend.alignment.gpu_alignment import (
    GPUAlignmentWorkspace,
    compare_dna_gpu,
    process_chunk_gpu,
)


# =========================================================
# 1. DNA ENCODING TESTS
# =========================================================

def test_encode_dna():
    encoded = encode_dna("ATGC")

    assert isinstance(encoded, np.ndarray)
    assert encoded.dtype == np.uint8
    assert encoded.tolist() == [0, 1, 2, 3]


def test_encode_dna_lowercase():
    assert encode_dna("atgc").tolist() == [0, 1, 2, 3]


def test_encode_dna_invalid_base():
    with pytest.raises(ValueError):
        encode_dna("ATGX")


def test_encode_dna_empty_sequence():
    with pytest.raises(ValueError):
        encode_dna("")


# =========================================================
# 2. CPU ALIGNMENT TESTS
# =========================================================

def test_cpu_exact_matches():
    results = compare_dna(
        target="ATGC",
        genome="AATGCTATGC",
        chromosome="chr1",
        start_position=0,
        max_mismatches=0,
    )

    assert len(results) == 2
    assert results[0]["position"] == 1
    assert results[1]["position"] == 6
    assert all(r["mismatches"] == 0 for r in results)


def test_cpu_mismatch_threshold():
    results = compare_dna(
        target="ATGC",
        genome="ATCCATGC",
        max_mismatches=1,
    )

    assert len(results) == 2
    assert results[0]["mismatches"] == 1
    assert results[1]["mismatches"] == 0


def test_cpu_target_longer_than_genome():
    results = compare_dna(
        target="ATGCG",
        genome="ATGC",
        max_mismatches=0,
    )

    assert results == []


def test_cpu_chunk_position():
    chunk = {
        "chromosome": "chr1",
        "sequence": "AATGCT",
        "start_position": 100,
    }

    results = process_chunk_cpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert results[0]["chromosome"] == "chr1"
    assert results[0]["position"] == 101


# =========================================================
# 3. GPU ALIGNMENT TESTS
# =========================================================

GPU_REQUIRED = pytest.mark.skipif(
    not cuda.is_available(),
    reason="CUDA GPU is not available",
)


@GPU_REQUIRED
def test_gpu_exact_mismatch_counts():
    counts = compare_dna_gpu(
        genome_sequence="ATCCATGC",
        target_sequence="ATGC",
        max_mismatches=1,
    )

    assert counts.tolist() == [1, 2, 2, 1, 0]


@GPU_REQUIRED
def test_gpu_match_flags():
    counts, flags = compare_dna_gpu(
        genome_sequence="ATCCATGC",
        target_sequence="ATGC",
        max_mismatches=1,
        return_flags=True,
    )

    assert counts.tolist() == [1, 2, 2, 1, 0]
    assert flags.tolist() == [1, 0, 0, 1, 1]


@GPU_REQUIRED
def test_gpu_target_longer_than_genome():
    counts = compare_dna_gpu(
        genome_sequence="ATGC",
        target_sequence="ATGCG",
        max_mismatches=0,
    )

    assert counts.size == 0


# =========================================================
# 4. GPU WORKSPACE TESTS
# =========================================================

@GPU_REQUIRED
def test_gpu_workspace_context_manager():
    with GPUAlignmentWorkspace() as workspace:
        counts = compare_dna_gpu(
            genome_sequence="ATGC",
            target_sequence="ATGC",
            workspace=workspace,
        )

        assert counts.tolist() == [0]


# =========================================================
# 5. GPU CHUNK PROCESSING TESTS
# =========================================================

@GPU_REQUIRED
def test_gpu_chunk_position_and_chromosome():
    chunk = {
        "chromosome": "chr4",
        "sequence": "AATGCT",
        "start_position": 500,
    }

    results = process_chunk_gpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert results == [
        {
            "chromosome": "chr4",
            "position": 501,
            "sequence": "ATGC",
            "mismatches": 0,
        }
    ]


@GPU_REQUIRED
def test_gpu_chunk_without_matches():
    chunk = {
        "chromosome": "chr2",
        "sequence": "CCCCCCCC",
        "start_position": 1000,
    }

    results = process_chunk_gpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert results == []
