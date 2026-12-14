# src/pipeline.py
from src.parser import parse_fasta
from src.cleaner import clean_sequence
from src.chunker import chunk_sequence
from src.off_target import find_off_targets
from src.validator import validate_fasta_file
from src.logger import log
from src.config import load_config
from src.guide_validator import validate_guide_rna
from src.slicer import slice_sequence  # Import the new slicer

def run_full_pipeline(guide_rna, slice_limit=None):
    config = load_config()
    pipeline_cfg = config["pipeline"]
    
    fasta_file_path = pipeline_cfg["fasta_file_path"]
    chunk_size = pipeline_cfg["chunk_size"]
    overlap = pipeline_cfg["overlap"]
    max_mismatches = pipeline_cfg["max_mismatches"]

    log.info(f"Starting pipeline for guide: {guide_rna}")
    
    # 0. VALIDATE GUIDE RNA
    is_guide_valid, guide_msg = validate_guide_rna(guide_rna)
    if not is_guide_valid:
        log.error(f"Pipeline aborted: {guide_msg}")
        raise ValueError(guide_msg)

    # 1. VALIDATE FASTA FILE
    is_valid, msg = validate_fasta_file(fasta_file_path)
    if not is_valid:
        log.error(f"Pipeline failed: {msg}")
        raise ValueError(f"Pipeline failed: {msg}")
    log.info("File validation passed.")
    
    # 2. Parse & Clean
    log.info("Step 2: Parsing FASTA file...")
    raw_data = parse_fasta(fasta_file_path)
    
    if isinstance(raw_data, dict):
        raw_sequence = list(raw_data.values())[0]
    else:
        raw_sequence = raw_data

    clean_seq = clean_sequence(raw_sequence)
    
    # NEW: Slice the sequence if a limit is provided (useful for quick testing)
    if slice_limit is not None:
        log.info(f"Slicing sequence to first {slice_limit} bases...")
        clean_seq = slice_sequence(clean_seq, 0, slice_limit)
    
    # 3. Chunk
    log.info("Step 3: Chunking sequence...")
    chunks = chunk_sequence(clean_seq, chunk_size=chunk_size, overlap=overlap)
    log.info(f"Generated {len(chunks)} chunks.")
    
    # 4. Scan for Off-Targets
    log.info("Step 4: Scanning for off-targets...")
    off_targets = find_off_targets(guide_rna, chunks, max_mismatches=max_mismatches)
    log.info(f"Found {len(off_targets)} potential off-target sites.")
    
    log.info("Pipeline Complete!")
    return {"chunks": len(chunks), "off_targets": len(off_targets)}

if __name__ == "__main__":
    test_guide = "ACGTACGTACGTACGTACGT" 
    
    # Try running it with a slice limit of 50,000 bases for a fast test
    try:
        results = run_full_pipeline(test_guide, slice_limit=50000)
        print(f"Final Result: {results}")
    except Exception as e:
        print(f"Error running pipeline: {e}")