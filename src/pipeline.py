# src/pipeline.py
from src.parser import parse_fasta
from src.cleaner import clean_sequence
from src.chunker import chunk_sequence
from src.off_target import find_off_targets
from src.validator import validate_fasta_file
from src.logger import log  # Import our new logger

def run_full_pipeline(fasta_file_path, guide_rna):
    log.info(f"Starting pipeline for guide: {guide_rna}")
    
    # 0. VALIDATE FILE
    is_valid, msg = validate_fasta_file(fasta_file_path)
    if not is_valid:
        log.error(f"Pipeline failed: {msg}")
        raise ValueError(f"Pipeline failed: {msg}")
    log.info("File validation passed.")
    
    # 1. Parse & Clean
    log.info("Step 1: Parsing FASTA file...")
    raw_data = parse_fasta(fasta_file_path)
    
    if isinstance(raw_data, dict):
        raw_sequence = list(raw_data.values())[0]
    else:
        raw_sequence = raw_data

    clean_seq = clean_sequence(raw_sequence)
    
    # 2. Chunk
    log.info("Step 2: Chunking sequence...")
    chunks = chunk_sequence(clean_seq, chunk_size=10000, overlap=20)
    log.info(f"Generated {len(chunks)} chunks.")
    
    # 3. Scan for Off-Targets
    log.info("Step 3: Scanning for off-targets...")
    off_targets = find_off_targets(guide_rna, chunks, max_mismatches=3)
    log.info(f"Found {len(off_targets)} potential off-target sites.")
    
    log.info("Pipeline Complete!")
    return {"chunks": len(chunks), "off_targets": len(off_targets)}