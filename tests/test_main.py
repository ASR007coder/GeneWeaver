import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

import main


class TestMainApplication(unittest.TestCase):

    @patch("main.run_fasta_pipeline")
    @patch("builtins.input", return_value="   ")
    def test_empty_query_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn(
            "Error: DNA query sequence cannot be empty",
            output.getvalue()
        )
        mock_pipeline.assert_not_called()

    @patch(
        "main.run_fasta_pipeline",
        side_effect=ValueError("Query sequence contains invalid DNA bases")
    )
    @patch("builtins.input", side_effect=["atnx", ""])
    def test_invalid_query_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn(
            "Error: Query sequence contains invalid DNA bases",
            output.getvalue()
        )

    @patch("main.run_fasta_pipeline", return_value=[1, 2])
    @patch("builtins.input", side_effect=["atcg", ""])
    def test_valid_query_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn("Query DNA:   ATCG", output.getvalue())
        self.assertIn("max mismatches: 1", output.getvalue())
        self.assertIn("Total matches found: 2", output.getvalue())

    @patch("main.run_fasta_pipeline", return_value=[1, 2])
    @patch("builtins.input", side_effect=["ATCG", "3"])
    def test_custom_mismatch_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn("max mismatches: 3", output.getvalue())
        self.assertEqual(
            mock_pipeline.call_args.kwargs["max_mismatches"], 3
        )

    @patch("main.run_fasta_pipeline")
    @patch("builtins.input", side_effect=["ATCG", "abc"])
    def test_invalid_mismatch_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn(
            "Error: Maximum mismatches must be a whole number",
            output.getvalue()
        )
        mock_pipeline.assert_not_called()

    @patch("main.run_fasta_pipeline")
    @patch("builtins.input", side_effect=["ATCG", "-1"])
    def test_negative_mismatch_input(self, mock_input, mock_pipeline):
        output = StringIO()

        with redirect_stdout(output):
            main.main()

        self.assertIn(
            "Error: Maximum mismatches cannot be negative",
            output.getvalue()
        )
        mock_pipeline.assert_not_called()


if __name__ == "__main__":
    unittest.main()
