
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


if __name__ == "__main__":
    unittest.main()
