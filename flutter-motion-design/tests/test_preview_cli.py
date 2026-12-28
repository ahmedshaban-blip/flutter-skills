"""check and build from the command line."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

import preview_fixtures as fx

mp = fx.mp
minimal = fx.minimal
EXAMPLE_SPEC = fx.EXAMPLE_SPEC
EXAMPLE_PAGE = fx.EXAMPLE_PAGE
TEMPLATE = fx.TEMPLATE


class CommandLineTest(unittest.TestCase):
    def test_build_writes_a_page_and_says_where(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "nested", "preview.html")
            stdout = StringIO()
            with redirect_stdout(stdout):
                mp.main(["build", EXAMPLE_SPEC, "-o", out])
            self.assertTrue(os.path.isfile(out))
            self.assertIn("open it:", stdout.getvalue())

    def test_a_bad_spec_exits_2_and_names_the_field_on_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = minimal()
            raw["screen"]["tokens"]["colors"]["surface"] = "white"
            path = os.path.join(tmp, "spec.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(raw, fh)
            stderr = StringIO()
            with redirect_stderr(stderr):
                code = mp.main(["build", path, "-o", os.path.join(tmp, "x.html")])
            self.assertEqual(code, mp.EXIT_BAD_SPEC)
            self.assertIn("screen.tokens.colors.surface", stderr.getvalue())
            self.assertIn("#1A1A1A", stderr.getvalue())
            self.assertFalse(os.path.exists(os.path.join(tmp, "x.html")))

    def test_check_prints_the_numbers_without_writing_anything(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                stdout = StringIO()
                with redirect_stdout(stdout):
                    code = mp.main(["check", EXAMPLE_SPEC])
                self.assertEqual(code, 0)
                self.assertEqual(os.listdir(tmp), [])
            finally:
                os.chdir(cwd)
        text = stdout.getvalue()
        self.assertIn("600 ms", text)
        self.assertIn("outCubic", text)
        self.assertIn("35 ms", text)
        self.assertIn("list.stagger", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
