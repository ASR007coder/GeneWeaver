# src/summary_generator.py
import os

def generate_markdown_summary(results, output_file="analysis_summary.md"):
    """
    Generates a clean Markdown report from the pipeline results dictionary.
    """
    guide = results.get("guide_rna", "N/A")
    chunks = results.get("total_chunks_processed", 0)
    off_targets_count = results.get("total_off_targets_found", 0)
    details = results.get("off_target_details", [])

    lines = [
        "# GeneWeaver Analysis Summary",
        "",
        f"- **Target Guide RNA:** `{guide}`",
        f"- **Total Chunks Processed:** {chunks}",
        f"- **Total Off-Targets Found:** {off_targets_count}",
        "",
        "## Top Off-Target Details",
        ""
    ]

    if not details:
        lines.append("No off-target sites were found within the mismatch threshold.")
    else:
        lines.append("| Chunk ID | Sequence Snippet | Mismatches |")
        lines.append("|----------|------------------|------------|")
        for item in details[:10]:  # Show top 10
            lines.append(
                f"| {item.get('chunk_id')} | `{item.get('sequence', '')[:20]}` | {item.get('mismatches')} |"
            )

    content = "\n".join(lines)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✅ Markdown summary saved to {output_file}")
    return os.path.abspath(output_file)

if __name__ == "__main__":
    dummy_results = {
        "guide_rna": "ACGTACGTACGTACGTACGT",
        "total_chunks_processed": 4017,
        "total_off_targets_found": 1,
        "off_target_details": [
            {"chunk_id": 42, "sequence": "ACGTACGTACGTACGTACGA", "mismatches": 1}
        ]
    }
    generate_markdown_summary(dummy_results, "test_summary.md")