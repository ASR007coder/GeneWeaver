
import statistics
import time

import numpy as np
from numba import cuda

from backend.alignment.cpu_alignment import compare_dna
from backend.alignment.gpu_alignment import (
    GPUAlignmentWorkspace,
    compare_dna_gpu,
)


CHUNK_SIZES = {
    "Small": 10_000,
    "Medium": 100_000,
    "Large": 500_000,
}

TARGET = "ATGCGTACGATCGTAGCTAG"
MAX_MISMATCHES = 1
THREADS_PER_BLOCK = 128
REPETITIONS = 5


def generate_genome(length, seed=42):
    """Generate reproducible DNA data with known target matches."""
    rng = np.random.default_rng(seed)
    bases = np.array(["A", "T", "G", "C"])

    genome = rng.choice(bases, size=length)

    # Insert known exact matches at predictable positions.
    positions = [100, length // 2, length - 100]

    for position in positions:
        genome[position:position + len(TARGET)] = list(TARGET)

    return "".join(genome.tolist())


def normalize_cpu_results(results):
    """Keep only fields needed for CPU/GPU comparison."""
    return {
        (
            item["chromosome"],
            item["position"],
            item["sequence"],
            item["mismatches"],
        )
        for item in results
    }


def normalize_gpu_results(genome, mismatch_counts, match_flags, start_position):
    """Convert GPU output arrays into comparable match records."""
    results = set()

    for index, matched in enumerate(match_flags):
        if matched:
            results.add(
                (
                    "chr1",
                    start_position + index,
                    genome[index:index + len(TARGET)],
                    int(mismatch_counts[index]),
                )
            )

    return results


def benchmark_dataset(name, genome, workspace):
    start_position = 0

    # CPU benchmark
    cpu_times = []
    cpu_results = None

    for _ in range(REPETITIONS):
        start = time.perf_counter()

        results = compare_dna(
            target=TARGET,
            genome=genome,
            chromosome="chr1",
            start_position=start_position,
            max_mismatches=MAX_MISMATCHES,
        )

        elapsed = (time.perf_counter() - start) * 1000
        cpu_times.append(elapsed)
        cpu_results = normalize_cpu_results(results)

    # GPU warm-up
    compare_dna_gpu(
        genome_sequence=genome,
        target_sequence=TARGET,
        max_mismatches=MAX_MISMATCHES,
        workspace=workspace,
        threads_per_block=THREADS_PER_BLOCK,
        return_flags=True,
    )

    # GPU benchmark
    gpu_kernel_times = []
    gpu_total_times = []
    gpu_results = None

    for _ in range(REPETITIONS):
        mismatch_counts, match_flags, timings = compare_dna_gpu(
            genome_sequence=genome,
            target_sequence=TARGET,
            max_mismatches=MAX_MISMATCHES,
            workspace=workspace,
            threads_per_block=THREADS_PER_BLOCK,
            return_flags=True,
            return_timings=True,
        )

        gpu_kernel_times.append(timings["kernel_time_ms"])
        gpu_total_times.append(timings["total_time_ms"])

        gpu_results = normalize_gpu_results(
            genome,
            mismatch_counts,
            match_flags,
            start_position,
        )

    # Correctness verification
    if cpu_results != gpu_results:
        raise AssertionError(
            f"{name}: CPU and GPU results do not match!"
        )

    return {
        "dataset": name,
        "size": len(genome),
        "cpu_ms": statistics.median(cpu_times),
        "gpu_kernel_ms": statistics.median(gpu_kernel_times),
        "gpu_total_ms": statistics.median(gpu_total_times),
        "matches": len(cpu_results),
        "correct": True,
    }


def main():
    if not cuda.is_available():
        raise RuntimeError("CUDA GPU is not available.")

    print("\nGENEWEAVER CPU VS GPU BENCHMARK")
    print("=" * 100)

    print(
        f"{'Dataset':<12}"
        f"{'Bases':<12}"
        f"{'CPU (ms)':<16}"
        f"{'GPU Kernel (ms)':<20}"
        f"{'GPU Total (ms)':<18}"
        f"{'Matches':<12}"
        f"{'Correct':<10}"
    )

    print("-" * 100)

    workspace = GPUAlignmentWorkspace()

    try:
        for name, size in CHUNK_SIZES.items():
            genome = generate_genome(size, seed=42 + size)

            result = benchmark_dataset(name, genome, workspace)

            print(
                f"{result['dataset']:<12}"
                f"{result['size']:<12,}"
                f"{result['cpu_ms']:<16.4f}"
                f"{result['gpu_kernel_ms']:<20.4f}"
                f"{result['gpu_total_ms']:<18.4f}"
                f"{result['matches']:<12}"
                f"{'PASS' if result['correct'] else 'FAIL':<10}"
            )

    finally:
        workspace.close()

    print("=" * 100)
    print("Benchmark and correctness testing completed.")


if __name__ == "__main__":
    main()
