
import unittest
import csv
from pathlib import Path

from integration.pipeline import (
    AlignmentResult,
    save_results_to_csv
)


class TestCSVExport(unittest.TestCase):

    def setUp(self):
        self.output_file = Path("tests/temp_results.csv")

    def tearDown(self):
        self.output_file.unlink(missing_ok=True)

    def test_valid_csv_export(self):
        results = [
            AlignmentResult("chr1", 0, "ATCG", 0),
            AlignmentResult("chr1", 4, "ATGG", 1)
        ]

        save_results_to_csv(results, self.output_file)

        with open(self.output_file, newline="", encoding="utf-8") as file:
            rows = list(csv.reader(file))

        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0], "chromosome")
        self.assertEqual(rows[1][2], "ATCG")

    def test_negative_genomic_position(self):
        results = [
            AlignmentResult("chr1", -1, "ATCG", 0)
        ]

        with self.assertRaises(ValueError):
            save_results_to_csv(results, self.output_file)

    def test_negative_mismatch_count(self):
        results = [
            AlignmentResult("chr1", 0, "ATCG", -1)
        ]

        with self.assertRaises(ValueError):
            save_results_to_csv(results, self.output_file)

    def test_invalid_result_object(self):
        results = ["invalid"]

        with self.assertRaises(TypeError):
            save_results_to_csv(results, self.output_file)

    def test_empty_results_export(self):
        save_results_to_csv([], self.output_file)

        with open(self.output_file, newline="", encoding="utf-8") as file:
            rows = list(csv.reader(file))

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], [
            "chromosome",
            "genomic_position",
            "matched_sequence",
            "mismatch_count"
        ])

    def test_nested_directory_creation(self):
        nested_file = Path("tests/temp_folder/results.csv")

        try:
            save_results_to_csv([], nested_file)
            self.assertTrue(nested_file.exists())
        finally:
            nested_file.unlink(missing_ok=True)
            nested_file.parent.rmdir()

    def test_multiple_chromosomes_export(self):
        results = [
            AlignmentResult("chr1", 0, "ATCG", 0),
            AlignmentResult("chr2", 5, "GGTA", 1)
        ]

        save_results_to_csv(results, self.output_file)

        with open(self.output_file, newline="", encoding="utf-8") as file:
            rows = list(csv.reader(file))

        self.assertEqual(rows[1][0], "chr1")
        self.assertEqual(rows[2][0], "chr2")

    def test_zero_mismatch_count(self):
        results = [
            AlignmentResult("chr1", 0, "ATCG", 0)
        ]

        save_results_to_csv(results, self.output_file)
        self.assertTrue(self.output_file.exists())

    def test_special_chromosome_name(self):
        results = [
            AlignmentResult("chr1_random", 0, "ATCG", 0)
        ]

        save_results_to_csv(results, self.output_file)

        with open(self.output_file, newline="", encoding="utf-8") as file:
            rows = list(csv.reader(file))

        self.assertEqual(rows[1][0], "chr1_random")


if __name__ == "__main__":
    unittest.main()
