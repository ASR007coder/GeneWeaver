# GeneWeaver – GPU-Accelerated CRISPR Alignment Engine

GeneWeaver is a bioinformatics project that searches large genomic DNA sequences for regions similar to a given CRISPR target sequence.

It uses CPU and NVIDIA GPU computing to accelerate DNA sequence comparison, while chunk-based processing helps manage memory usage when working with large genomic datasets.

---

## Working Flow

The following diagram illustrates how data moves through GeneWeaver, from user input to the final results. Each large box represents a phase, and each smaller box represents an individual processing stage.

```text
╔═════════════════════════════════════════════════════════════╗
║  PHASE 1  ·  INPUT AND PARSING                              ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 1. INPUT                                          │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Reference genome in FASTA format                │    ║
║    │ • Target DNA sequence                             │    ║
║    │ • Maximum allowed mismatch threshold              │    ║
║    └───────────────────────────────────────────────────┘    ║
║                              │                              ║
║                              ▼                              ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 2. FASTA PARSING                                  │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • BioPython reads the FASTA file                  │    ║
║    │ • Extracts chromosome names and DNA sequences     │    ║
║    └───────────────────────────────────────────────────┘    ║
║                                                             ║
╚═════════════════════════════════════════════════════════════╝
                               │
                               ▼
╔═════════════════════════════════════════════════════════════╗
║  PHASE 2  ·  PREPARATION                                    ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 3. PREPROCESSING                                  │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Validate DNA characters                         │    ║
║    │ • Convert sequences into a consistent format      │    ║
║    │ • Preserve original genomic positions             │    ║
║    └───────────────────────────────────────────────────┘    ║
║                              │                              ║
║                              ▼                              ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 4. CHUNKING                                       │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Divide large genomes into smaller chunks        │    ║
║    │ • Each chunk stores chromosome, sequence and      │    ║
║    │   original starting position                      │    ║
║    │ • Overlap helps handle chunk boundaries           │    ║
║    └───────────────────────────────────────────────────┘    ║
║                              │                              ║
║                              ▼                              ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 5. DNA ENCODING                                   │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • A = 0    T = 1    G = 2    C = 3                ║
║    │ • Store encoded sequences as NumPy arrays         │    ║
║    └───────────────────────────────────────────────────┘    ║
║                                                             ║
╚═════════════════════════════════════════════════════════════╝
                               │
                               ▼
╔═════════════════════════════════════════════════════════════╗
║  PHASE 3  ·  ALIGNMENT ENGINE                               ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 6. ALIGNMENT ENGINE                               │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Select the CPU or GPU processing backend        │    ║
║    └─────────────────────────┬─────────────────────────┘    ║
║                              │                              ║
║                ┌─────────────┴─────────────┐                ║
║                │                           │                ║
║                ▼                           ▼                ║
║    ┌───────────────────────┐   ┌───────────────────────┐    ║
║    │ CPU ALIGNMENT         │   │ GPU ALIGNMENT         │    ║
║    ├───────────────────────┤   ├───────────────────────┤    ║
║    │ • Sequential scanning│   │ • Parallel processing │    ║
║    │ • Window-by-window   │   │ • CUDA threads        │    ║
║    │   comparison         │   │ • One thread per      │    ║
║    │ • Counts mismatches  │   │   genomic window      │    ║
║    │                       │   │ • Counts mismatches  │    ║
║    └───────────────────────┘   └───────────────────────┘    ║
║                │                           │                ║
║                └─────────────┬─────────────┘                ║
║                              │                              ║
╚═════════════════════════════════════════════════════════════╝
                               │
                               ▼
╔═════════════════════════════════════════════════════════════╗
║  PHASE 4  ·  ANALYSIS                                       ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 7. RESULT COLLECTION                              │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Collect chromosome names and genomic positions  │    ║
║    │ • Store matching sequences and mismatch counts    │    ║
║    └───────────────────────────────────────────────────┘    ║
║                              │                              ║
║                              ▼                              ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 8. BIOLOGICAL FILTERING                           │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Check PAM compatibility                         │    ║
║    │ • Perform candidate scoring and ranking            │    ║
║    └───────────────────────────────────────────────────┘    ║
║                                                             ║
╚═════════════════════════════════════════════════════════════╝
                               │
                               ▼
╔═════════════════════════════════════════════════════════════╗
║  PHASE 5  ·  OUTPUT                                         ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 9. RESULT GENERATION                              │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Prepare matching genomic locations              │    ║
║    │ • Display mismatch counts and performance data     │    ║
║    └───────────────────────────────────────────────────┘    ║
║                              │                              ║
║                              ▼                              ║
║    ┌───────────────────────────────────────────────────┐    ║
║    │ 10. TEXTUAL DASHBOARD                             │    ║
║    ├───────────────────────────────────────────────────┤    ║
║    │ • Display results and processing progress          │    ║
║    │ • Show GPU information                             │    ║
║    │ • Present CPU and GPU execution timings            │    ║
║    └───────────────────────────────────────────────────┘    ║
║                                                             ║
╚═════════════════════════════════════════════════════════════╝
```
