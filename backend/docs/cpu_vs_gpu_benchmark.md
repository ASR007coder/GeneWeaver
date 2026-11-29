
# GeneWeaver – Week 3 Day 6
## CPU vs GPU Benchmark and Correctness Testing

### 1. Objective

Compare CPU and GPU DNA alignment performance using identical genomic datasets and verify that both engines return consistent results.

### 2. Benchmark Configuration

- GPU: NVIDIA GeForce GTX 1650 Laptop GPU
- GPU memory: 4 GB
- Python: 3.11.4
- GPU engine: Numba CUDA
- Target sequence: ATGCGTACGATCGTAGCTAG
- Maximum mismatches: 1
- CUDA threads per block: 128
- Repetitions: 5
- Timing statistic: Median

### 3. Benchmark Results

| Dataset | Bases | CPU Time (ms) | GPU Kernel (ms) | GPU Total (ms) |
|---|---:|---:|---:|---:|
| Small | 10,000 | 15.7944 | 0.4239 | 4.7023 |
| Medium | 100,000 | 125.4631 | 0.3142 | 11.0372 |
| Large | 500,000 | 644.3679 | 0.3553 | 81.8451 |

### 4. Performance Comparison

| Dataset | GPU Total-Time Speedup |
|---|---:|
| Small | 3.36x |
| Medium | 11.37x |
| Large | 7.88x |

Speedup is calculated as CPU execution time divided by GPU total execution time.

### 5. Correctness Verification

| Verification | Result |
|---|---|
| Small dataset | PASS |
| Medium dataset | PASS |
| Large dataset | PASS |
| Genomic positions | MATCH |
| Matched sequences | MATCH |
| Mismatch counts | MATCH |

Both alignment engines returned identical results for all three test datasets.

### 6. GPU Memory Usage

- GPU memory before benchmark: Not recorded yet.
- GPU memory after benchmark: Not recorded yet.
- GPU capacity: 4 GB.

Memory measurements must be added after collecting them.

### 7. Observations

1. GPU total execution time was lower than CPU execution time for all three datasets.
2. GPU kernel execution was considerably faster than the complete GPU execution.
3. Memory transfers, encoding and allocation contribute to total GPU execution time.
4. The GPU performance warning about grid occupancy was non-fatal.
5. All three datasets passed correctness verification.

### 8. Conclusion

The initial benchmark demonstrates that the CUDA alignment engine can outperform the CPU implementation on the tested datasets, including when GPU overhead is included.

Further testing with larger datasets and actual genomic chunks is required before drawing conclusions about full-genome performance.

The measured results are baseline experimental observations, not guaranteed performance figures.
