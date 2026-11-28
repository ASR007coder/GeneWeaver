GeneWeaver -- CUDA Kernel Performance Benchmark

Benchmark configurations


- Chunk sizes: 10,000, 100,000 and 500,000 bases.
- CUDA block sizes: 64, 128 and 256 threads.
- Repetitions: 5 per configuration.
- Target sequence length: 20 bases.
- Target caching: Enabled using GPUAlignmentWorkspace.


Results
Chunk size   Block size   Kernel time (ms)   Total time (ms)

    10,000           64             0.3941            4.2060
    10,000          128             0.1591            1.8664
    10,000          256             0.3627            3.3013
   100,000           64             0.4446           15.0315
   100,000          128             0.5935           17.6139
   100,000          256             0.3803           20.6300
   500,000           64             0.5346          111.3006
   500,000          128             0.5881          101.1739
   500,000          256             0.6305           88.6898

   
Observations


1. CUDA block-size performance varies with genomic chunk size.
2. 128 threads produced the lowest total time for 10,000 bases.
3. 64 threads produced the lowest total time for 100,000 bases.
4. 256 threads produced the lowest total time for 500,000 bases.
5. Total execution time was substantially higher than kernel execution
   time.
6. GPU memory allocation, data transfers and CPU encoding should be
   investigated for further optimization.


Conclusion
The existing CUDA alignment kernel successfully processed all benchmark
configurations. The default block size remains 128 pending further
repeated measurements and memory-transfer experiments.
Measurement notes
- Kernel time measures CUDA kernel execution separately.
- Total time includes sequence encoding, memory allocation, data
  transfers, synchronization and other surrounding execution work
  measured by the benchmark.
- These measurements are an initial baseline from the tested system,
  not a guarantee of performance on other GPUs or systems.