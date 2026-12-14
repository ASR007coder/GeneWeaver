# src/benchmark.py
import time
from src.cleaner import clean_sequence
from src.chunker import chunk_sequence
from src.off_target import find_off_targets

def run_benchmark():
    print("⏱️ Starting Pipeline Benchmark...\n")
    
    # 1. Create a fake DNA sequence (1 Million base pairs) for testing
    print("Generating 1,000,000 base pair test sequence...")
    test_sequence = "ACGT" * 250000 
    
    # --- BENCHMARK CLEANING ---
    start_time = time.perf_counter()
    clean_seq = clean_sequence(test_sequence)
    clean_time = time.perf_counter() - start_time
    print(f"✅ Cleaning 1M bases: {clean_time:.4f} seconds")
    
    # --- BENCHMARK CHUNKING ---
    start_time = time.perf_counter()
    chunks = chunk_sequence(clean_seq, chunk_size=10000, overlap=20)
    chunk_time = time.perf_counter() - start_time
    print(f"✅ Chunking into {len(chunks)} chunks: {chunk_time:.4f} seconds")
    
    # --- BENCHMARK OFF-TARGET SCAN ---
    test_guide = "ACGTACGTACGTACGTACGT"
    start_time = time.perf_counter()
    off_targets = find_off_targets(test_guide, chunks, max_mismatches=3)
    scan_time = time.perf_counter() - start_time
    print(f"✅ Scanning {len(chunks)} chunks for off-targets: {scan_time:.4f} seconds")
    
    print(f"\n📊 Total Pipeline Time: {clean_time + chunk_time + scan_time:.4f} seconds")

if __name__ == "__main__":
    run_benchmark()