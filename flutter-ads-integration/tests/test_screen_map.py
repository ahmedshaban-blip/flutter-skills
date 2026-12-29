"""The screen map script: one pass, deterministic, and it skips what it should."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "screen_map.py"


def build_project(root):
    (root / "lib" / "features" / "home").mkdir(parents=True)
    (root / "lib" / "features" / "auth").mkdir(parents=True)
    (root / "lib" / "models").mkdir(parents=True)
    (root / "lib" / "l10n").mkdir(parents=True)
    (root / "test").mkdir(parents=True)
    (root / "lib" / "main.dart").write_text(
        "MaterialApp(routes: {'/': (c) => HomeScreen(), '/login': (c) => LoginScreen()});\n")
    (root / "lib" / "features" / "home" / "home_screen.dart").write_text("// home\n" * 40)
    (root / "lib" / "features" / "auth" / "login_screen.dart").write_text("// login\n" * 20)
    (root / "lib" / "features" / "home" / "home_screen.g.dart").write_text("// generated\n")
    (root / "lib" / "models" / "user_screen.dart").write_text("// not a screen\n")
    (root / "lib" / "l10n" / "strings_screen.dart").write_text("// not a screen\n")
    (root / "test" / "home_screen.dart").write_text("// test\n")


def run(root):
    out = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root / "lib")],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


class MapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build_project(self.root)
        self.data = run(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def by_name(self):
        return {s["screen"]: s for s in self.data["screens"]}

    def test_it_finds_the_screens(self):
        self.assertEqual(sorted(self.by_name()), ["home_screen", "login_screen"])

    def test_it_reports_the_file_and_line_count(self):
        home = self.by_name()["home_screen"]
        self.assertTrue(home["file"].endswith("home_screen.dart"))
        self.assertEqual(home["lines"], 40)

    def test_it_maps_the_routes(self):
        self.assertEqual(self.by_name()["home_screen"]["routes"], ["/"])
        self.assertEqual(self.by_name()["login_screen"]["routes"], ["/login"])

    def test_it_skips_generated_tests_models_and_l10n(self):
        names = self.by_name()
        self.assertNotIn("user_screen", names)
        self.assertNotIn("strings_screen", names)
        self.assertEqual(len(self.data["screens"]), 2)

    def test_it_marks_the_candidates(self):
        self.assertFalse(self.by_name()["login_screen"]["candidate"])
        self.assertTrue(self.by_name()["home_screen"]["candidate"])

    def test_it_writes_the_file_when_asked(self):
        out = self.root / ".ads" / "screen_map.json"
        subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root / "lib"),
                        "--out", str(out)], capture_output=True, text=True, check=True)
        names = [s["screen"] for s in json.loads(out.read_text())["screens"]]
        self.assertEqual(sorted(names), ["home_screen", "login_screen"])

    def test_a_missing_root_is_an_error_not_a_crash(self):
        out = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root / "nope")],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 1)
        self.assertIn("error", out.stdout)


if __name__ == "__main__":
    unittest.main()
