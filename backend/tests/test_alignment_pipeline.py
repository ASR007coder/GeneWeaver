
import pytest
import numpy as np
from numba import cuda

from backend.alignment.dna_encoding import encode_dna
from backend.alignment.cpu_alignment import process_chunk_cpu
from backend.alignment.gpu_alignment import (
    GPUAlignmentWorkspace,
    process_chunk_gpu,
    compare_dna_gpu,
)


# --------------------------------------------------
# 1. DNA Encoding
# --------------------------------------------------

def test_dna_encoding_pipeline():
    encoded = encode_dna("ATGC")

    assert isinstance(encoded, np.ndarray)
    assert encoded.dtype == np.uint8
    assert encoded.tolist() == [0, 1, 2, 3]


# --------------------------------------------------
# 2. CPU Chunk Processing
# --------------------------------------------------

def test_cpu_chunk_processing():
    chunk = {
        "chromosome": "chr1",
        "sequence": "AATGCTATGC",
        "start_position": 100,
    }

    results = process_chunk_cpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert len(results) == 2
    assert results[0]["position"] == 101
    assert results[1]["position"] == 106

    assert all(
        result["chromosome"] == "chr1"
        for result in results
    )


# --------------------------------------------------
# 3. GPU Mismatch Counting
# --------------------------------------------------

@pytest.mark.skipif(
    not cuda.is_available(),
    reason="CUDA GPU is not available",
)
def test_gpu_mismatch_counting():
    mismatch_counts, match_flags = compare_dna_gpu(
        "AATGCTATGC",
        "ATGC",
        max_mismatches=0,
        return_flags=True,
    )

    assert mismatch_counts.shape == (7,)
    assert match_flags.shape == (7,)

    assert mismatch_counts[1] == 0
    assert mismatch_counts[6] == 0

    assert match_flags[1] == 1
    assert match_flags[6] == 1


# --------------------------------------------------
# 4. GPU Chunk Processing
# --------------------------------------------------

@pytest.mark.skipif(
    not cuda.is_available(),
    reason="CUDA GPU is not available",
)
def test_gpu_chunk_processing():
    chunk = {
        "chromosome": "chr1",
        "sequence": "AATGCTATGC",
        "start_position": 100,
    }

    workspace = GPUAlignmentWorkspace()

    try:
        results = process_chunk_gpu(
            chunk,
            target_sequence="ATGC",
            max_mismatches=0,
            workspace=workspace,
        )
    finally:
        workspace.close()

    assert len(results) == 2
    assert results[0]["position"] == 101
    assert results[1]["position"] == 106


# --------------------------------------------------
# 5. CPU and GPU Result Consistency
# --------------------------------------------------

@pytest.mark.skipif(
    not cuda.is_available(),
    reason="CUDA GPU is not available",
)
def test_cpu_gpu_result_consistency():
    chunk = {
        "chromosome": "chr1",
        "sequence": "AATGCTATGC",
        "start_position": 100,
    }

    cpu_results = process_chunk_cpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=1,
    )

    workspace = GPUAlignmentWorkspace()

    try:
        gpu_results = process_chunk_gpu(
            chunk,
            target_sequence="ATGC",
            max_mismatches=1,
            workspace=workspace,
        )
    finally:
        workspace.close()

    def normalize(results):
        return sorted(
            (
                result["chromosome"],
                result["position"],
                result["sequence"],
                result["mismatches"],
            )
            for result in results
        )

    assert normalize(cpu_results) == normalize(gpu_results)


# --------------------------------------------------
# 6. Invalid Input Handling
# --------------------------------------------------

def test_invalid_dna_input():
    with pytest.raises(ValueError):
        encode_dna("ATGX")


def test_empty_dna_input():
    with pytest.raises(ValueError):
        encode_dna("")


# --------------------------------------------------
# 7. Target Longer Than Chunk
# --------------------------------------------------

def test_target_longer_than_chunk():
    chunk = {
        "chromosome": "chr1",
        "sequence": "AT",
        "start_position": 100,
    }

    cpu_results = process_chunk_cpu(
        chunk,
        target_sequence="ATGC",
        max_mismatches=0,
    )

    assert cpu_results == []

    if not cuda.is_available():
        pytest.skip("CUDA GPU is not available")

    workspace = GPUAlignmentWorkspace()

    try:
        gpu_results = process_chunk_gpu(
            chunk,
            target_sequence="ATGC",
            max_mismatches=0,
            workspace=workspace,
        )
    finally:
        workspace.close()

    assert gpu_results == []
