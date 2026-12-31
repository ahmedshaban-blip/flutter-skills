import unittest

from csvmd.render import escape_cell, render_markdown
from csvmd.table import Table, build_table


class Render(unittest.TestCase):
    def test_pipe_is_escaped(self):
        self.assertEqual(escape_cell("a|b"), "a\\|b")

    def test_header_separator_and_rows(self):
        out = render_markdown(build_table("a,b\n1,2\n"))
        self.assertEqual(out, "| a | b |\n| --- | --- |\n| 1 | 2 |\n")

    def test_empty_cell(self):
        out = render_markdown(build_table("a,b\n,2\n"))
        self.assertIn("|  | 2 |", out)

    def test_right_alignment_marker(self):
        table = Table(header=["n"], rows=[["1"]], alignments=["right"])
        self.assertEqual(render_markdown(table), "| n |\n| ---: |\n| 1 |\n")

    def test_default_alignment_is_left(self):
        table = Table(header=["n"], rows=[["1"]])
        self.assertIn("| --- |", render_markdown(table))


if __name__ == "__main__":
    unittest.main()
