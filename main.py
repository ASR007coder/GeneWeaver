from integration.pipeline import run_fasta_pipeline


def main():
    print("================================")
    print("       GeneWeaver Engine")
    print("================================")

    fasta_path = "data/sample_genome.fasta"
    query_dna = input("Enter DNA query sequence: ").strip().upper()

    if not query_dna:
        print("Error: DNA query sequence cannot be empty")
        return

    mismatch_input = input("Enter maximum mismatches (default 1): ").strip()

    try:
        max_mismatches = int(mismatch_input) if mismatch_input else 1

        if max_mismatches < 0:
            print("Error: Maximum mismatches cannot be negative")
            return

    except ValueError:
        print("Error: Maximum mismatches must be a whole number")
        return

    output_csv = "results/alignment_results.csv"

    print(f"Input FASTA: {fasta_path}")
    print(f"Query DNA:   {query_dna} (max mismatches: {max_mismatches})")

    try:
        results = run_fasta_pipeline(
            fasta_file=fasta_path,
            query_sequence=query_dna,
            output_file=output_csv,
            max_mismatches=max_mismatches
        )

        print(f"Total matches found: {len(results)}")
        print(f"Results saved to: {output_csv}")

    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
