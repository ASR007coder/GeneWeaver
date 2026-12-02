
import unittest
from pathlib import Path
from parser.fasta_parser import parse_fasta


class TestFastaParser(unittest.TestCase):

    def test_valid_fasta_file(self):
        test_file = Path("tests/temp_valid.fasta")
        test_file.write_text(">chr1\natcg\n", encoding="ascii")

        try:
            records = parse_fasta(test_file)
            self.assertEqual(records, [("chr1", "ATCG")])
        finally:
            test_file.unlink(missing_ok=True)

    def test_missing_fasta_file(self):
        with self.assertRaises(FileNotFoundError):
            parse_fasta("tests/missing.fasta")

    def test_empty_fasta_file(self):
        test_file = Path("tests/temp_empty.fasta")
        test_file.write_text("", encoding="ascii")

        try:
            records = parse_fasta(test_file)
            self.assertEqual(records, [])
        finally:
            test_file.unlink(missing_ok=True)

    def test_multiple_sequences(self):
        test_file = Path("tests/temp_multiple.fasta")
        test_file.write_text(
            ">chr1\nATCG\n>chr2\nGGTA\n",
            encoding="ascii"
        )

        try:
            records = parse_fasta(test_file)
            self.assertEqual(
                records,
                [("chr1", "ATCG"), ("chr2", "GGTA")]
            )
        finally:
            test_file.unlink(missing_ok=True)

    def test_sequence_id_with_description(self):
        test_file = Path("tests/temp_description.fasta")
        test_file.write_text(
            ">chr1 chromosome one\nATCG\n",
            encoding="ascii"
        )

        try:
            records = parse_fasta(test_file)
            self.assertEqual(records, [("chr1", "ATCG")])
        finally:
            test_file.unlink(missing_ok=True)

    def test_invalid_dna_characters_are_preserved(self):
        test_file = Path("tests/temp_invalid.fasta")
        test_file.write_text(">chr1\nATNX\n", encoding="ascii")

        try:
            records = parse_fasta(test_file)
            self.assertEqual(records, [("chr1", "ATNX")])
        finally:
            test_file.unlink(missing_ok=True)

    def test_header_without_sequence(self):
        test_file = Path("tests/temp_header.fasta")
        test_file.write_text(">chr1\n", encoding="ascii")

        try:
            records = parse_fasta(test_file)
            self.assertEqual(records, [("chr1", "")])
        finally:
            test_file.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
