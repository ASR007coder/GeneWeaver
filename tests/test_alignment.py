
import unittest
from alignment.cpu_alignment import find_matches


class TestAlignmentValidation(unittest.TestCase):

    def test_lowercase_sequences(self):
        results = find_matches("atcg", "atc")
        self.assertEqual(results, [(0, 0)])

    def test_invalid_reference_base(self):
        with self.assertRaises(ValueError):
            find_matches("ATCX", "ATC")

    def test_invalid_query_base(self):
        with self.assertRaises(ValueError):
            find_matches("ATCG", "ATN")

    def test_negative_mismatches(self):
        with self.assertRaises(ValueError):
            find_matches("ATCG", "ATC", -1)

    def test_invalid_mismatch_type(self):
        with self.assertRaises(TypeError):
            find_matches("ATCG", "ATC", 1.5)

    def test_empty_query(self):
        results = find_matches("ATCG", "")
        self.assertEqual(results, [])

    def test_query_longer_than_reference(self):
        results = find_matches("AT", "ATCG")
        self.assertEqual(results, [])

    def test_match_at_final_position(self):
        results = find_matches("AATCG", "TCG")
        self.assertEqual(results, [(2, 0)])

    def test_mismatch_limit(self):
        results = find_matches("ATCA", "ATCG", 1)
        self.assertEqual(results, [(0, 1)])


if __name__ == "__main__":
    unittest.main()
