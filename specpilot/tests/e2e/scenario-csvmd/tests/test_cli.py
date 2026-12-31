import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from csvmd.cli import main


def run_cli(argv, stdin_text=None):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        if stdin_text is None:
            code = main(argv)
        else:
            with mock.patch("sys.stdin", io.StringIO(stdin_text)):
                code = main(argv)
    return code, out.getvalue(), err.getvalue()


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "data.csv"
        self.path.write_text("a,b\n1,2\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_happy_path(self):
        code, out, err = run_cli([str(self.path)])
        self.assertEqual(code, 0)
        self.assertEqual(out, "| a | b |\n| --- | --- |\n| 1 | 2 |\n")
        self.assertEqual(err, "")

    def test_stdin(self):
        code, out, _ = run_cli(["-"], stdin_text="x\n9\n")
        self.assertEqual(code, 0)
        self.assertIn("| x |", out)

    def test_missing_file(self):
        code, out, err = run_cli([str(Path(self.tmp.name) / "nope.csv")])
        self.assertEqual(code, 1)
        self.assertIn("no such file", err)
        self.assertEqual(out, "")

    def test_empty_file(self):
        empty = Path(self.tmp.name) / "empty.csv"
        empty.write_text("", encoding="utf-8")
        code, out, err = run_cli([str(empty)])
        self.assertEqual(code, 1)
        self.assertIn("no header row", err)
        self.assertEqual(out, "")

    def test_ragged_row_warns_prints_and_exits_one(self):
        ragged = Path(self.tmp.name) / "ragged.csv"
        ragged.write_text("a,b,c\n1,2\n", encoding="utf-8")
        code, out, err = run_cli([str(ragged)])
        self.assertEqual(code, 1)
        self.assertIn("line 2 has 2 cells", err)
        self.assertIn("| 1 | 2 |  |", out)

    def test_undecodable_file_reports_and_exits_one(self):
        bad = Path(self.tmp.name) / "latin1.csv"
        bad.write_bytes("name,city\nJos\xe9,Cairo\n".encode("latin-1"))
        code, out, err = run_cli([str(bad)])
        self.assertEqual(code, 1)
        self.assertIn("cannot decode", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(out, "")

    def test_dry_run_writes_no_file(self):
        target = Path(self.tmp.name) / "out.md"
        code, out, _ = run_cli([str(self.path), "--dry-run", "--output", str(target)])
        self.assertEqual(code, 0)
        self.assertFalse(target.exists())
        self.assertIn("dry run: 1 rows, 2 columns, no file written", out)

    def test_output_file(self):
        target = Path(self.tmp.name) / "out.md"
        code, out, _ = run_cli([str(self.path), "--output", str(target)])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertEqual(target.read_text(encoding="utf-8"), "| a | b |\n| --- | --- |\n| 1 | 2 |\n")


class AlignFlag(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "data.csv"
        self.path.write_text("name,age\nada,36\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_align_right_aligns_numeric_column(self):
        code, out, _ = run_cli([str(self.path), "--align"])
        self.assertEqual(code, 0)
        self.assertIn("| --- | ---: |", out)

    def test_without_align_every_column_is_left(self):
        code, out, _ = run_cli([str(self.path)])
        self.assertEqual(code, 0)
        self.assertIn("| --- | --- |", out)


if __name__ == "__main__":
    unittest.main()
