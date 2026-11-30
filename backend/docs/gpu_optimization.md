
# GeneWeaver – GPU Optimization and Memory Management


### 1. GPU Architecture

The alignment engine uses a custom CUDA kernel implemented with Numba CUDA.

Each CUDA thread evaluates one possible genomic window and counts mismatches against the target sequence.

### 2. DNA Encoding

DNA bases are encoded using NumPy uint8:

- A = 0
- T = 1
- G = 2
- C = 3

This compact representation reduces the size of encoded DNA arrays compared with storing individual bases as strings.

### 3. CUDA Configuration

The current benchmark uses 128 threads per block.

Earlier experiments tested 64, 128 and 256 threads per block. The best configuration may depend on dataset size and hardware.

### 4. GPU Memory Management

The implementation uses:

- Encoded DNA arrays with uint8.
- Separate GPU allocations for genomic data and result arrays.
- GPU target-sequence caching through GPUAlignmentWorkspace.
- Workspace cleanup after processing.
- Chunk-based execution to avoid requiring the entire genome in GPU memory.

### 5. Chunk Processing

The GPU wrapper processes genomic chunks independently.

Each chunk retains its chromosome and original genomic start position.

Cross-boundary matching requires overlap between adjacent chunks. The chunking and result-merging components must coordinate overlap and duplicate handling.

### 6. Benchmark Observations

The latest benchmark completed successfully for:

- 10,000 bases
- 100,000 bases
- 500,000 bases

All three datasets passed CPU/GPU correctness comparison.

### 7. Known Limitations

- Small CUDA workloads may produce low-occupancy performance warnings.
- GPU total execution time includes overhead beyond kernel execution.
- Peak GPU memory usage has not yet been measured.
- Full-genome performance has not been established.
- Dask compatibility requires verification against the actual scheduler.

### 8. Conclusion

The current CUDA alignment implementation is tested and benchmarked for the datasets listed in the Week 3 report.

Further integration and validation are required before declaring the complete application ready.
