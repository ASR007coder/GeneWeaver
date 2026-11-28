
import statistics
import time

import numpy as np
from numba import cuda

from backend.alignment.gpu_alignment import (
    GPUAlignmentWorkspace,
    compare_dna_gpu
)


# --------------------------------------------------
# Benchmark Configuration
# --------------------------------------------------

BLOCK_SIZES = [64, 128, 256]

CHUNK_SIZES = [
    10_000,
    100_000,
    500_000
]

TARGET_LENGTH = 20
REPETITIONS = 5


# --------------------------------------------------
# Generate Random DNA Sequence
# --------------------------------------------------

def generate_dna_sequence(length, seed=42):
    """
    Generate a reproducible random DNA sequence.
    """

    rng = np.random.default_rng(seed)

    bases = np.array(["A", "T", "G", "C"])

    sequence = rng.choice(
        bases,
        size=length
    )

    return "".join(sequence.tolist())


# --------------------------------------------------
# Benchmark One Configuration
# --------------------------------------------------

def benchmark_configuration(
    genome,
    target,
    block_size,
    workspace
):
    """
    Warm up CUDA and measure kernel and total execution time.
    """

    kernel_times = []
    total_times = []

    # Warm-up run: initializes CUDA and compiles the kernel.
    compare_dna_gpu(
        genome_sequence=genome,
        target_sequence=target,
        workspace=workspace,
        threads_per_block=block_size,
        return_flags=True
    )

    # Measured runs.
    for _ in range(REPETITIONS):

        _, _, timings = compare_dna_gpu(
            genome_sequence=genome,
            target_sequence=target,
            workspace=workspace,
            threads_per_block=block_size,
            return_flags=True,
            return_timings=True
        )

        kernel_times.append(
            timings["kernel_time_ms"]
        )

        total_times.append(
            timings["total_time_ms"]
        )

    return {
        "kernel_time_ms": statistics.median(kernel_times),
        "total_time_ms": statistics.median(total_times)
    }


# --------------------------------------------------
# Run Complete Benchmark
# --------------------------------------------------

def benchmark_gpu_alignment():
    """
    Benchmark different CUDA block sizes and genomic chunk sizes.
    """

    if not cuda.is_available():
        raise RuntimeError(
            "CUDA GPU is not available. Cannot run benchmark."
        )

    print("\nGENEWEAVER GPU ALIGNMENT BENCHMARK")
    print("=" * 85)

    print(
        f"{'Chunk Size':<15}"
        f"{'Block Size':<15}"
        f"{'Kernel (ms)':<18}"
        f"{'Total (ms)':<18}"
    )

    print("-" * 85)

    all_results = []

    for chunk_size in CHUNK_SIZES:

        print(f"\nTesting genomic chunk size: {chunk_size:,}")

        genome = generate_dna_sequence(
            chunk_size,
            seed=42 + chunk_size
        )

        target = genome[:TARGET_LENGTH]

        workspace = GPUAlignmentWorkspace()

        try:

            for block_size in BLOCK_SIZES:

                timings = benchmark_configuration(
                    genome=genome,
                    target=target,
                    block_size=block_size,
                    workspace=workspace
                )

                result = {
                    "chunk_size": chunk_size,
                    "block_size": block_size,
                    "kernel_time_ms": timings["kernel_time_ms"],
                    "total_time_ms": timings["total_time_ms"]
                }

                all_results.append(result)

                print(
                    f"{chunk_size:<15,}"
                    f"{block_size:<15}"
                    f"{timings['kernel_time_ms']:<18.4f}"
                    f"{timings['total_time_ms']:<18.4f}"
                )

        finally:
            workspace.close()

    print("\n" + "=" * 85)

    # Find the fastest measured configuration.
    fastest = min(
        all_results,
        key=lambda result: result["total_time_ms"]
    )

    print("\nFASTEST CONFIGURATION")
    print("-" * 40)
    print(f"Chunk size : {fastest['chunk_size']:,}")
    print(f"Block size : {fastest['block_size']}")
    print(f"Kernel time: {fastest['kernel_time_ms']:.4f} ms")
    print(f"Total time : {fastest['total_time_ms']:.4f} ms")

    print("\nBenchmark completed successfully.")

    return all_results


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":

    benchmark_gpu_alignment()
