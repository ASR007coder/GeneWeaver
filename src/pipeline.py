# src/pipeline.py
from src.parser import parse_fasta
from src.cleaner import clean_sequence
from src.chunker import chunk_sequence
from src.off_target import find_off_targets

def run_full_pipeline(fasta_file_path, guide_rna):
    print(f"🚀 Starting GeneWeaver Pipeline for guide: {guide_rna}")
    
    # 1. Parse & Clean
    print("Step 1: Parsing FASTA file...")
    raw_data = parse_fasta(fasta_file_path)
    
    # FIX: If parse_fasta returns a dictionary, extract the sequence string
    if isinstance(raw_data, dict):
        # Get the first value from the dictionary (the DNA string)
        raw_sequence = list(raw_data.values())[0]
    else:
        raw_sequence = raw_data

    clean_seq = clean_sequence(raw_sequence)
    
    # 2. Chunk
    print("Step 2: Chunking sequence...")
    chunks = chunk_sequence(clean_seq, chunk_size=10000, overlap=20)
    print(f" -> Generated {len(chunks)} chunks.")
    
    # 3. Scan for Off-Targets
    print("Step 3: Scanning for off-targets...")
    off_targets = find_off_targets(guide_rna, chunks, max_mismatches=3)
    print(f" -> Found {len(off_targets)} potential off-target sites.")
    
    print("✅ Pipeline Complete!")
    return {"chunks": len(chunks), "off_targets": len(off_targets)}

if __name__ == "__main__":
    fasta_path = "src/chr21.fasta" 
    test_guide = "ACGTACGTACGTACGTACGT" 
    
    try:
        results = run_full_pipeline(fasta_path, test_guide)
        print(f"Final Result: {results}")
    except Exception as e:
        print(f"Error running pipeline: {e}")