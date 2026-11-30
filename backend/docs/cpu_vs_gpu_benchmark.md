# GeneWeaver – CPU vs GPU Benchmark and Correctness Testing

## 1. Objective

Compare CPU and GPU DNA alignment performance using identical genomic datasets and verify that both engines return consistent results.

## 2. Benchmark Configuration

- GPU: NVIDIA GeForce GTX 1650 Laptop GPU
- GPU memory: 4 GB
- Python: 3.11.4
- NVIDIA Driver: 591.74
- CUDA version reported by driver: 13.1
- GPU engine: Numba CUDA
- Target sequence: `ATGCGTACGATCGTAGCTAG`
- Maximum mismatches: 1
- CUDA threads per block: 128
- Repetitions: 5
- Timing statistic: Median
- Benchmark date: November 30, 2026

## 3. Benchmark Results

| Dataset | Bases | CPU Time (ms) | GPU Kernel (ms) | GPU Total (ms) |
|---|---:|---:|---:|---:|
| Small | 10,000 | 12.8128 | 0.1626 | 1.6038 |
| Medium | 100,000 | 123.1970 | 0.2566 | 11.0254 |
| Large | 500,000 | 624.2476 | 0.3927 | 59.2500 |

## 4. Performance Comparison

| Dataset | GPU Total-Time Speedup |
|---|---:|
| Small | 7.99x |
| Medium | 11.18x |
| Large | 10.54x |

Speedup is calculated as:

**Speedup = CPU execution time / GPU total execution time**

## 5. Correctness Verification

### CPU/GPU Benchmark Verification

| Verification | Result |
|---|---|
| Small dataset | PASS |
| Medium dataset | PASS |
| Large dataset | PASS |
| Genomic positions | MATCH |
| Matched sequences | MATCH |
| Mismatch counts | MATCH |

Both alignment engines returned identical results for all three benchmark datasets.

### Automated Test Suite

- Total tests collected: 59
- Passed: 59
- Failed: 0
- Warnings: 4
- Test execution time: 10.80 seconds

The four warnings were Numba performance warnings about low GPU occupancy for relatively small workloads. They did not cause test failures.

## 6. GPU Memory Usage

- GPU memory capacity: 4096 MiB (4 GB)
- GPU memory after benchmark: 0 MiB used
- GPU utilization at the snapshot: 0%
- GPU memory before benchmark: Not recorded
- Peak GPU memory during benchmark: Not recorded

**Note:** The 0 MiB value is a post-execution snapshot from `nvidia-smi`. It does not represent peak GPU memory usage during processing.

## 7. Observations

1. GPU total execution time was lower than CPU execution time for all three tested datasets.
2. GPU kernel execution time was lower than complete GPU execution time.
3. Encoding, memory allocation, memory transfers and synchronization contribute to total GPU execution time.
4. The Numba warnings about grid occupancy were non-fatal.
5. All three benchmark datasets passed CPU/GPU correctness comparison.
6. All 59 automated tests passed.
7. The benchmark tested datasets up to 500,000 bases. Full-genome performance has not yet been established.

## 8. Conclusion

The latest benchmark demonstrates that the CUDA alignment engine achieved lower total execution times than the CPU implementation on all three tested datasets.

The CPU/GPU comparison and automated test suite completed successfully.

Further testing with larger datasets and actual genomic chunks is required before drawing conclusions about full-genome performance. Peak GPU memory usage was not measured in this benchmark.

The reported values are actual experimental measurements for this configuration, not guaranteed performance figures.