import numpy as np
import pytest
from numba import cuda

from backend.alignment.gpu_alignment import (
    GPUAlignmentWorkspace,
    compare_dna_gpu,
    process_chunk_gpu,
)


pytestmark = pytest.mark.skipif(
    not cuda.is_available(),
    reason="CUDA GPU is not available",
)


def test_compare_dna_without_flags_returns_only_mismatch_counts():
    """The default API returns exact mismatch counts, not a tuple."""
    counts = compare_dna_gpu(
        genome_sequence="ATGCAGGC",
        target_sequence="ATGC",
        max_mismatches=4,
    )

    expected = np.array([0, 4, 4, 3, 1], dtype=np.int32)

    assert isinstance(counts, np.ndarray)
    np.testing.assert_array_equal(counts, expected)


def test_compare_dna_with_flags_returns_counts_and_flags():
    counts, flags = compare_dna_gpu(
        genome_sequence="ATGCAGGC",
        target_sequence="ATGC",
        max_mismatches=1,
        return_flags=True,
    )

    np.testing.assert_array_equal(
        counts,
        np.array([0, 4, 4, 3, 1], dtype=np.int32),
    )
    np.testing.assert_array_equal(
        flags,
        np.array([1, 0, 0, 0, 1], dtype=np.uint8),
    )


def test_workspace_context_manager_releases_cached_target():
    with GPUAlignmentWorkspace() as workspace:
        workspace.get_target(
            np.array([0, 1, 2, 3], dtype=np.uint8)
        )

        assert workspace._target_device is not None
        assert workspace._target_host is not None

    assert workspace._target_device is None
    assert workspace._target_host is None


def test_workspace_can_be_reused_across_chunks():
    chunk_one = {
        "chromosome": "chr1",
        "sequence": "ATGCAGGC",
        "start_position": 1000,
    }
    chunk_two = {
        "chromosome": "chr2",
        "sequence": "TTTTATGC",
        "start_position": 5000,
    }

    with GPUAlignmentWorkspace() as workspace:
        results_one = process_chunk_gpu(
            chunk_one,
            target_sequence="ATGC",
            max_mismatches=0,
            workspace=workspace,
        )
        results_two = process_chunk_gpu(
            chunk_two,
            target_sequence="ATGC",
            max_mismatches=0,
            workspace=workspace,
        )

    assert results_one == [
        {
            "chromosome": "chr1",
            "window_index": 0,
            "position": 1000,
            "sequence": "ATGC",
            "mismatches": 0,
        }