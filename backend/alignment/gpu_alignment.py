
import time

import numpy as np
from numba import cuda
from numba.cuda.cudadrv.driver import CudaAPIError

from backend.alignment.dna_encoding import encode_dna


# --------------------------------------------------
# 1. CUDA Alignment Kernel
# --------------------------------------------------

@cuda.jit
def compare_dna_kernel(
    genome,
    target,
    mismatch_counts,
    match_flags,
    max_mismatches
):
    idx = cuda.grid(1)

    if idx < mismatch_counts.size:
        mismatches = 0

        # Count ALL mismatches to preserve exact counts.
        for j in range(target.size):
            if genome[idx + j] != target[j]:
                mismatches += 1

        mismatch_counts[idx] = mismatches

        if mismatches <= max_mismatches:
            match_flags[idx] = 1
        else:
            match_flags[idx] = 0


# --------------------------------------------------
# 2. GPU Workspace
# --------------------------------------------------

class GPUAlignmentWorkspace:
    """
    Reuses the encoded target and its GPU allocation
    across multiple chunk-processing calls.

    Use one workspace per controlled GPU worker.
    Do not share it between concurrent GPU tasks.
    """

    def __init__(self):
        self._target_host = None
        self._target_device = None

    def get_target(self, target):
        """
        Return cached target allocation.

        Upload a new target if the requested target
        differs from the cached target.
        """
        if (
            self._target_host is None
            or not np.array_equal(self._target_host, target)
        ):
            self._target_device = cuda.to_device(target)
            self._target_host = target.copy()

        return self._target_device

    def close(self):
        """
        Release references to cached target data.
        """
        self._target_device = None
        self._target_host = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False


# --------------------------------------------------
# 3. GPU DNA Comparison
# --------------------------------------------------

def compare_dna_gpu(
    genome_sequence,
    target_sequence,
    max_mismatches=0,
    return_flags=False,
    workspace=None,
    threads_per_block=128,
    return_timings=False
):
    """
    Compare a target DNA sequence against every possible
    window in a genomic sequence using the GPU.

    Parameters:
        genome_sequence: Genomic DNA string.
        target_sequence: Target DNA string.
        max_mismatches: Maximum allowed mismatches.
        return_flags: Return match flags when True.
        workspace: Optional GPU target cache.
        threads_per_block: CUDA threads per block.
        return_timings: Include kernel and total timings.

    Returns:
        mismatch_counts

    Optional returns:
        (mismatch_counts, match_flags)
        (mismatch_counts, timings)
        (mismatch_counts, match_flags, timings)
    """

    # Validate mismatch threshold.
    if (
        not isinstance(max_mismatches, int)
        or isinstance(max_mismatches, bool)
    ):
        raise TypeError("max_mismatches must be an integer")

    if max_mismatches < 0:
        raise ValueError("max_mismatches cannot be negative")

    # Validate CUDA block size.
    if (
        not isinstance(threads_per_block, int)
        or isinstance(threads_per_block, bool)
    ):
        raise TypeError("threads_per_block must be an integer")

    if threads_per_block <= 0:
        raise ValueError("threads_per_block must be positive")

    total_start = time.perf_counter()

    # Encode DNA sequences.
    genome = encode_dna(genome_sequence)
    target = encode_dna(target_sequence)

    # Target cannot be longer than genome.
    if target.size > genome.size:
        empty_counts = np.empty(0, dtype=np.int32)
        empty_flags = np.empty(0, dtype=np.uint8)

        if return_timings:
            timings = {
                "kernel_time_ms": 0.0,
                "total_time_ms": (
                    time.perf_counter() - total_start
                ) * 1000
            }

            if return_flags:
                return empty_counts, empty_flags, timings

            return empty_counts, timings

        if return_flags:
            return empty_counts, empty_flags

        return empty_counts

    # Check GPU availability.
    if not cuda.is_available():
        raise RuntimeError("CUDA GPU is not available.")

    num_windows = genome.size - target.size + 1

    # Initialize temporary device references.
    d_genome = None
    d_target = None
    d_mismatch_counts = None
    d_match_flags = None

    try:
        # Transfer genomic chunk to GPU.
        d_genome = cuda.to_device(genome)

        # Reuse target allocation when workspace is supplied.
        if workspace is not None:
            d_target = workspace.get_target(target)
        else:
            d_target = cuda.to_device(target)

        # Allocate output arrays.
        d_mismatch_counts = cuda.device_array(
            num_windows,
            dtype=np.int32
        )

        d_match_flags = cuda.device_array(
            num_windows,
            dtype=np.uint8
        )

        # Configure CUDA execution.
        blocks_per_grid = (
            num_windows + threads_per_block - 1
        ) // threads_per_block

        # Create CUDA events for kernel timing.
        if return_timings:
            kernel_start = cuda.event(timing=True)
            kernel_end = cuda.event(timing=True)

            kernel_start.record()

        # Execute CUDA kernel.
        compare_dna_kernel[
            blocks_per_grid,
            threads_per_block
        ](
            d_genome,
            d_target,
            d_mismatch_counts,
            d_match_flags,
            max_mismatches
        )

        if return_timings:
            kernel_end.record()
            cuda.synchronize()

            kernel_time_ms = cuda.event_elapsed_time(
                kernel_start,
                kernel_end
            )

        # Copy mismatch counts back to CPU.
        mismatch_counts = d_mismatch_counts.copy_to_host()

        # Copy flags only when the caller requests them.
        # This avoids an unnecessary GPU-to-CPU transfer.
        match_flags = None

        if return_flags:
            match_flags = d_match_flags.copy_to_host()

        # Calculate complete execution time.
        if return_timings:
            total_time_ms = (
                time.perf_counter() - total_start
            ) * 1000

            timings = {
                "kernel_time_ms": kernel_time_ms,
                "total_time_ms": total_time_ms
            }

            if return_flags:
                return mismatch_counts, match_flags, timings

            return mismatch_counts, timings

        if return_flags:
            return mismatch_counts, match_flags

        return mismatch_counts

    except (MemoryError, CudaAPIError) as exc:
        raise RuntimeError(
            "GPU memory allocation or CUDA operation failed. "
            "Try processing a smaller genomic chunk."
        ) from exc

    finally:
        # Release temporary device-array references.
        # Workspace retains its own cached target reference.
        d_genome = None
        d_mismatch_counts = None
        d_match_flags = None
        d_target = None


# --------------------------------------------------
# 4. Convert GPU Results into Match Records
# --------------------------------------------------

def find_gpu_matches(
    genome_sequence,
    target_sequence,
    max_mismatches=0,
    chromosome="chr1",
    start_position=0,
    workspace=None,
    threads_per_block=128
):
    """
    Return matching genomic windows with their
    chromosome and original genomic positions.
    """

    mismatch_counts, match_flags = compare_dna_gpu(
        genome_sequence=genome_sequence,
        target_sequence=target_sequence,
        max_mismatches=max_mismatches,
        return_flags=True,
        workspace=workspace,
        threads_per_block=threads_per_block
    )

    results = []

    for i in range(len(match_flags)):
        if match_flags[i] == 1:
            results.append({
                "chromosome": chromosome,
                "window_index": i,
                "position": start_position + i,
                "sequence": genome_sequence[
                    i:i + len(target_sequence)
                ].upper(),
                "mismatches": int(mismatch_counts[i])
            })

    return results


# --------------------------------------------------
# 5. Dask-Compatible GPU Chunk Function
# --------------------------------------------------

def process_chunk_gpu(
    chunk,
    target_sequence,
    max_mismatches=0,
    workspace=None,
    threads_per_block=128
):
    """
    Process one genomic chunk using the GPU alignment engine.

    Expected chunk format:

    {
        "chromosome": "chr1",
        "sequence": "ATGCAGGC",
        "start_position": 1000
    }
    """

    # Validate chunk structure.
    if not isinstance(chunk, dict):
        raise TypeError("Chunk must be a dictionary")

    required_fields = {
        "chromosome",
        "sequence",
        "start_position"
    }

    if not required_fields.issubset(chunk):
        raise ValueError(
            "Chunk must contain chromosome, sequence "
            "and start_position"
        )

    chromosome = chunk["chromosome"]
    sequence = chunk["sequence"]
    start_position = chunk["start_position"]

    # Validate metadata.
    if not isinstance(chromosome, str) or not chromosome:
        raise ValueError("Invalid chromosome name")

    if (
        not isinstance(start_position, int)
        or isinstance(start_position, bool)
    ):
        raise TypeError("start_position must be an integer")

    if start_position < 0:
        raise ValueError("start_position cannot be negative")

    # Process the chunk using the GPU engine.
    return find_gpu_matches(
        genome_sequence=sequence,
        target_sequence=target_sequence,
        max_mismatches=max_mismatches,
        chromosome=chromosome,
        start_position=start_position,
        workspace=workspace,
        threads_per_block=threads_per_block
    )
