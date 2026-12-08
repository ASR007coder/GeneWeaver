
import unittest
import csv
from pathlib import Path

from integration.pipeline import (
    run_alignment,
    run_fasta_pipeline,
    summarize_results
)


class TestGeneWeaverPipeline(unittest.TestCase):

    def test_exact_and_mismatch_alignment(self):
        results = run_alignment(
            "chr1", "ATCGATGG", "ATCG", max_mismatches=1
        )
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].mismatch_count, 0)
        self.assertEqual(results[1].mismatch_count, 1)

    def test_end_to_end_fasta_to_csv(self):
        test_fasta = Path("tests/temp_test.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text(">chr1\nATCGATCG\n", encoding="ascii")

        try:
            results = run_fasta_pipeline(
                test_fasta, "ATCG", test_csv, max_mismatches=0
            )
            self.assertEqual(len(results), 2)
            self.assertTrue(test_csv.exists())
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_missing_fasta_file(self):
        with self.assertRaises(FileNotFoundError):
            run_fasta_pipeline(
                "tests/missing.fasta",
                "ATCG",
                "tests/temp_results.csv"
            )

    def test_invalid_dna_query(self):
        test_fasta = Path("tests/temp_test.fasta")
        test_fasta.write_text(">chr1\nATCGATCG\n", encoding="ascii")

        try:
            with self.assertRaises(ValueError):
                run_fasta_pipeline(
                    test_fasta,
                    "ATNX",
                    "tests/temp_results.csv"
                )
        finally:
            test_fasta.unlink(missing_ok=True)
            Path("tests/temp_results.csv").unlink(missing_ok=True)

    def test_empty_fasta_pipeline(self):
        test_fasta = Path("tests/temp_empty.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text("", encoding="ascii")

        try:
            results = run_fasta_pipeline(
                test_fasta, "ATCG", test_csv
            )
            self.assertEqual(results, [])
            self.assertTrue(test_csv.exists())
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_no_matching_sequence(self):
        test_fasta = Path("tests/temp_test.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text(">chr1\nAAAAAA\n", encoding="ascii")

        try:
            results = run_fasta_pipeline(
                test_fasta, "ATCG", test_csv
            )
            self.assertEqual(results, [])
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_multiple_chromosomes(self):
        test_fasta = Path("tests/temp_multiple.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text(
            ">chr1\nATCG\n>chr2\nATCG\n",
            encoding="ascii"
        )

        try:
            results = run_fasta_pipeline(
                test_fasta, "ATCG", test_csv
            )
            self.assertEqual(len(results), 2)
            self.assertEqual(
                [result.chromosome for result in results],
                ["chr1", "chr2"]
            )
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_different_query_sequences(self):
        results = run_alignment("chr1", "ATCGATGC", "ATG")
        self.assertEqual(
            [(r.genomic_position, r.mismatch_count) for r in results],
            [(4, 0)]
        )

    def test_multiple_matches_across_chromosomes(self):
        test_fasta = Path("tests/temp_multiple.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text(
            ">chr1\nATCGATCG\n>chr2\nATCG\n",
            encoding="ascii"
        )

        try:
            results = run_fasta_pipeline(
                test_fasta, "ATCG", test_csv
            )
            self.assertEqual(len(results), 3)
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_csv_output_content(self):
        test_fasta = Path("tests/temp_test.fasta")
        test_csv = Path("tests/temp_results.csv")
        test_fasta.write_text(">chr1\nATCG\n", encoding="ascii")

        try:
            run_fasta_pipeline(test_fasta, "ATCG", test_csv)

            with open(
                test_csv, newline="", encoding="utf-8"
            ) as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(rows[0]["chromosome"], "chr1")
            self.assertEqual(rows[0]["matched_sequence"], "ATCG")
            self.assertEqual(rows[0]["mismatch_count"], "0")
        finally:
            test_fasta.unlink(missing_ok=True)
            test_csv.unlink(missing_ok=True)

    def test_summarize_results(self):
        results = run_alignment(
            "chr1", "ATCGATGG", "ATCG", max_mismatches=1
        )

        summary = summarize_results(results)

        self.assertEqual(summary["total_matches"], 2)
        self.assertEqual(summary["perfect_matches"], 1)
        self.assertEqual(summary["mismatched_matches"], 1)

    def test_summarize_empty_results(self):
        summary = summarize_results([])

        self.assertEqual(summary["total_matches"], 0)
        self.assertEqual(summary["perfect_matches"], 0)
        self.assertEqual(summary["mismatched_matches"], 0)


if __name__ == "__main__":
    unittest.main()
