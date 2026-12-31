"""The detection script: one pass, deterministic, and honest about what it finds."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from project import build_project  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "detect.py"

def run(root, *extra):
    done = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root)] + list(extra),
                          capture_output=True, text=True)
    return done


class DetectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build_project(self.root)
        self.done = run(self.root)
        self.data = json.loads(self.done.stdout)

    def tearDown(self):
        self.tmp.cleanup()

    def test_it_runs_clean(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        self.assertEqual(self.done.stderr, "")

    def test_project_shape(self):
        self.assertEqual(self.data["project"]["name"], "demo")
        self.assertEqual(self.data["project"]["environment"]["flutter"], ">=3.16.0")
        self.assertEqual([p["kind"] for p in self.data["project"]["packages"]], ["app"])

    def test_platforms_and_flavors(self):
        self.assertEqual(self.data["platforms"], ["android", "ios"])
        self.assertEqual(self.data["flavors"], ["dev", "prod"])

    def test_entrypoints(self):
        self.assertEqual(self.data["entrypoints"], ["lib/main.dart", "lib/main_dev.dart"])

    def test_dependencies_carry_the_manifest_constraint(self):
        direct = self.data["dependencies"]["direct"]
        self.assertEqual(direct["http"], ["^1.2.0", "pub"])
        self.assertIn("patrol", self.data["dependencies"]["dev"])

    def test_tests_are_counted_by_kind(self):
        tests = self.data["tests"]
        self.assertEqual(tests["files"], 3)
        self.assertEqual(tests["integration"], 1)
        self.assertEqual(tests["widget"], 2)
        self.assertEqual(tests["unit"], 1)

    def test_localization_reports_the_missing_key(self):
        l10n = self.data["l10n"]
        self.assertTrue(l10n["enabled"])
        self.assertTrue(l10n["template"].endswith("app_en.arb"))
        self.assertEqual(l10n["missing"]["l10n/app_ar.arb"], ["bye"])
        self.assertEqual(l10n["missing_total"]["l10n/app_ar.arb"], 1)

    def test_assets_and_fonts(self):
        self.assertEqual(self.data["assets"]["entries"], 1)
        self.assertEqual(self.data["assets"]["fonts"], ["Cairo"])

    def test_release_signals(self):
        android = self.data["release"]["android"]
        self.assertEqual(android["application_id"], "com.example.demo")
        self.assertEqual(android["target_sdk"], "34")
        self.assertTrue(android["debug_signed_release"])
        self.assertEqual(self.data["release"]["ios"]["deployment_target"], "13.0")
        self.assertTrue(self.data["release"]["workflows"][0]["release"])

    def test_secret_candidates_never_carry_the_value(self):
        self.assertEqual(self.data["secrets"][0]["pattern"], "google-api-key")
        self.assertEqual(self.data["secrets"][0]["line"], 3)
        self.assertNotIn("AIzaSy", self.done.stdout)

    def test_signals_name_the_areas_per_file(self):
        screen = next(item for item in self.data["signals"]["files"]
                      if item["file"].endswith("home_screen.dart"))
        self.assertEqual(screen["areas"], ["l10n", "network"])

    def test_duplicates_and_unreferenced_files(self):
        self.assertEqual(len(self.data["duplicates"]), 1)
        self.assertEqual(len(self.data["duplicates"][0]["files"]), 2)
        self.assertIn("lib/features/home/home_screen.dart", self.data["unreferenced"])

    def test_it_is_deterministic(self):
        self.assertEqual(run(self.root).stdout, self.done.stdout)

    def test_it_writes_the_scratch_file(self):
        out = self.root / ".audit" / "detect.json"
        run(self.root, "--out", str(out))
        self.assertEqual(json.loads(out.read_text())["project"]["name"], "demo")

    def test_a_missing_root_is_an_error_not_a_crash(self):
        done = run(self.root / "nope")
        self.assertEqual(done.returncode, 1)
        self.assertIn("error", json.loads(done.stdout))


if __name__ == "__main__":
    unittest.main()


class DetectorFalsePositiveTest(unittest.TestCase):
    """Three shapes the detector used to report as defects and should not."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build_project(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def detect(self):
        done = run(self.root)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_a_literal_that_is_only_an_interpolation_is_not_hardcoded(self):
        self.write("lib/features/home/badge.dart",
                   "import 'package:flutter/material.dart';\n"
                   "Widget badge(int count) => Text('$count');\n")
        hardcoded = self.detect()["l10n"]["hardcoded"]
        self.assertNotIn("lib/features/home/badge.dart", [item["file"] for item in hardcoded])

    def test_real_copy_in_the_same_place_is_still_hardcoded(self):
        self.write("lib/features/home/badge.dart",
                   "import 'package:flutter/material.dart';\n"
                   "Widget badge(int count) => Text('$count items in your cart');\n")
        hardcoded = self.detect()["l10n"]["hardcoded"]
        self.assertIn("lib/features/home/badge.dart", [item["file"] for item in hardcoded])

    def test_every_shape_that_puts_copy_on_screen_is_counted(self):
        self.write("lib/features/home/probe.dart",
                   "import 'package:flutter/material.dart';\n"
                   "const String kFallback = 'Fajr';\n"
                   "Widget probe() => Column(children: <Widget>[\n"
                   "  Text('Change city'),\n"
                   "  Tooltip(message: 'Tap to reload', child: Icon(Icons.refresh)),\n"
                   "  Semantics(label: 'Next prayer', child: Icon(Icons.timer)),\n"
                   "  Text(kFallback),\n"
                   "  TextSpan(text: 'Updated at'),\n"
                   "  IconButton(tooltip: 'Refresh the list', onPressed: null),\n"
                   "]);\n")
        counts = {item["file"]: item["count"] for item in self.detect()["l10n"]["hardcoded"]}
        self.assertEqual(counts.get("lib/features/home/probe.dart"), 6)

    def test_a_const_string_nothing_shows_is_not_copy(self):
        self.write("lib/features/home/keys.dart",
                   "import 'package:flutter/material.dart';\n"
                   "const String kRoute = 'settings';\n"
                   "Widget probe() => Text(kRoute);\n")
        counts = {item["file"]: item["count"] for item in self.detect()["l10n"]["hardcoded"]}
        self.assertEqual(counts.get("lib/features/home/keys.dart"), 1,
                         "the Text(kRoute) use counts once, the declaration does not")

    def test_a_shared_import_block_is_not_a_duplicate_block(self):
        imports = "".join("import 'package:flutter/material.dart';\n" for _ in range(9))
        self.write("lib/features/home/one.dart", imports + "class One {}\n")
        self.write("lib/features/home/two.dart", imports + "class Two {}\n")
        duplicates = self.detect()["duplicates"]
        pairs = [tuple(item["files"]) for item in duplicates]
        self.assertNotIn(("lib/features/home/one.dart", "lib/features/home/two.dart"), pairs)
        self.assertIn(("lib/core/dup_a.dart", "lib/core/dup_b.dart"), pairs)

    def test_arb_metadata_in_the_template_is_not_a_missing_translation(self):
        self.write("l10n/app_en.arb",
                   '{"hello": "Hello", "@hello": {"description": "greeting"}}')
        self.write("l10n/app_ar.arb", '{"hello": "marhaba"}')
        data = self.detect()["l10n"]
        self.assertEqual(data["missing"], {})
        self.assertEqual(data["missing_total"], {})
