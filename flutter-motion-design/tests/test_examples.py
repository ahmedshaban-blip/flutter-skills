"""Example files: named after rows, importing the current library, and small."""
import importlib.util
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pick", ROOT / "scripts" / "pick.py")
pick = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pick)

CAT = (ROOT / "references" / "catalogue.md").read_text(encoding="utf-8")
ROWS = [dict(zip(pick.KEYS, c)) for c in pick.table(CAT, "## Rows", "## Implicit widget index", 11)]
BY_ID = {r["id"]: r for r in ROWS}


class Examples(unittest.TestCase):
    def test_every_example_is_named_after_a_row(self):
        names = {p.stem for p in (ROOT / "examples").glob("*.dart")}
        self.assertIn("motion_spec", names)
        unknown = sorted(names - set(BY_ID) - {"motion_spec"})
        self.assertEqual([], unknown, "examples named after no row")

    def test_relative_imports_resolve(self):
        for path in (ROOT / "examples").glob("*.dart"):
            for target in re.findall(r"import '(?!package:|dart:)([^']+)'", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / target).exists(), "%s imports missing %s" % (path.name, target))

    def test_examples_import_the_current_design_library(self):
        for path in (ROOT / "examples").glob("*.dart"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("package:flutter/material.dart", text, path.name)


class SizeRule(unittest.TestCase):
    def test_no_hand_written_file_over_150_lines(self):
        for path in list((ROOT / "examples").glob("*.dart")) + list((ROOT / "scripts").rglob("*.py")) + list((ROOT / "tests").rglob("*.py")):
            lines = len(path.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(lines, 150, "%s is %d lines" % (path.name, lines))


if __name__ == "__main__":
    unittest.main()
