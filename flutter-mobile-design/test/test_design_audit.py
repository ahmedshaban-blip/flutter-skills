"""The audit layer's own tests: the source rules, the token audit, the report and
its diff, and the three calibration fixtures that must grade the same every run."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import design_audit as audit  # noqa: E402

FIXTURES = os.path.join(SKILL, "assets", "fixtures")


class SourceRulesTest(unittest.TestCase):
    def test_each_rule_fires_with_file_and_line(self):
        files = audit.walk(os.path.join(FIXTURES, "slop"))
        findings = audit.scan_source(files)
        rules = {finding["rule"] for finding in findings}
        for rule in ("hex-colour", "material-colour", "gradient", "raw-font-family",
                     "raw-spacing", "raw-radius", "raw-font-size", "hardcoded-string", "lorem"):
            self.assertIn(rule, rules, rule)
        for finding in findings:
            self.assertEqual(finding["label"], "measured")
            self.assertTrue(finding["evidence"]["file"].endswith(".dart"))
            self.assertGreaterEqual(finding["evidence"]["line"], 1)

    def test_a_clean_screen_produces_nothing(self):
        files = audit.walk(os.path.join(FIXTURES, "clean"))
        self.assertEqual(audit.scan_source(files), [])


class TokenAuditTest(unittest.TestCase):
    def test_contrast_is_measured(self):
        self.assertEqual(audit.contrast("#000000", "#FFFFFF"), 21)

    def test_the_token_rules(self):
        tokens = {
            "colors": {"surface": "#FFFFFF", "text": "#EEEEEE", "danger": "#CC0000",
                       "outline": "#DDDDDD", "ghost": "#DDDDDD"},
            "space": {"s1": "8", "s2": "14"},
            "radius": {"a": "2", "b": "4", "c": "6", "d": "8", "e": "10", "f": "12"},
            "type": {"display": 34, "hero": 40},
            "pairs": [["text", "surface"]],
        }
        findings = audit.audit_tokens(tokens, "surface danger outline")
        rules = {finding["rule"] for finding in findings}
        for rule in ("pair-contrast", "spacing-off-grid", "radius-scale", "duplicate-colour",
                     "orphan-token", "type-role"):
            self.assertIn(rule, rules, rule)
        contrast = [f for f in findings if f["rule"] == "pair-contrast"][0]
        self.assertLess(contrast["evidence"]["value"], 4.5)


class ReportTest(unittest.TestCase):
    def test_grades_are_deterministic_and_named(self):
        self.assertEqual(audit.grade_for("design", [])["grade"], "A")
        self.assertEqual(audit.grade_for("design", [{"dimension": "design", "severity": "P0"}])["grade"], "D")
        self.assertEqual(audit.grade_for("design", [{"dimension": "design", "severity": "P1"}])["grade"], "B")

    def test_the_report_shape_and_the_diff(self):
        findings = [{"rule": "hex-colour", "severity": "P0", "dimension": "design",
                     "label": "judged", "evidence": {"file": "a.dart", "line": 1}, "message": "m"}]
        report = audit.build_report({"commit": "abc"}, findings,
                                    [{"id": "source", "status": "measured", "reason": "1 file"}],
                                    [{"check": "goldens", "reason": "no directory"}])
        self.assertEqual(report["schema"], "flutter-design-audit/1")
        self.assertTrue(report["estimated"])
        self.assertEqual(report["findingsWithoutEvidence"], 0)
        lines = audit.summary_lines(report, 6)
        self.assertLessEqual(len(lines), 6)
        self.assertTrue(any("skipped goldens" in line for line in lines))
        previous = {"generatedAt": "then", "findings": [{"rule": "a", "evidence": {"where": "x"}}]}
        current = {"findings": [{"rule": "a", "evidence": {"where": "x"}}, {"rule": "b", "evidence": {"where": "y"}}]}
        self.assertEqual(audit.diff_reports(previous, current),
                         {"previous": "then", "added": 1, "fixed": 0, "unchanged": 1})


class CalibrationTest(unittest.TestCase):
    def run_fixture(self, name):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "report.json")
            code = audit.main(["--src", os.path.join(FIXTURES, name),
                               "--tokens", os.path.join(FIXTURES, name, "tokens.json"),
                               "--out", out])
            with open(out, encoding="utf-8") as handle:
                return code, json.load(handle)

    def test_the_three_fixtures_grade_as_documented(self):
        _, slop = self.run_fixture("slop")
        self.assertEqual([g["grade"] for g in slop["grades"] if g["dimension"] == "design"], ["F"])
        self.assertTrue(any(f["severity"] == "P0" for f in slop["findings"]))

        _, clean = self.run_fixture("clean")
        self.assertEqual(clean["findings"], [])
        self.assertEqual([g["grade"] for g in clean["grades"] if g["dimension"] == "design"], ["A"])

        _, borderline = self.run_fixture("borderline")
        self.assertEqual(len(borderline["findings"]), 1)
        self.assertEqual(borderline["findings"][0]["rule"], "raw-font-size")
        self.assertEqual([g["grade"] for g in borderline["grades"] if g["dimension"] == "design"], ["B"])

    def test_a_missing_capture_cell_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            goldens = os.path.join(tmp, "goldens")
            os.makedirs(goldens)
            for name in ("a.png", "b.png"):
                open(os.path.join(goldens, name), "w").close()
            report = audit.run(audit.argparse.Namespace(
                src=os.path.join(FIXTURES, "clean"), tokens=os.path.join(FIXTURES, "clean", "tokens.json"),
                goldens=goldens, cells=12, prev=None, commit=None, strict=False))
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("missing-capture", rules)
            shortfall = [f for f in report["findings"] if f["rule"] == "missing-capture"][0]
            self.assertEqual(shortfall["evidence"]["value"], 10)
            self.assertIn("2 of 12 capture cells present", report["checks"][-1]["reason"])

    def test_a_skipped_check_is_never_a_pass(self):
        _, clean = self.run_fixture("clean")
        goldens = [check for check in clean["checks"] if check["id"] == "goldens"][0]
        self.assertEqual(goldens["status"], "skipped")
        self.assertIn("no golden directory", goldens["reason"])

    def test_strict_exits_non_zero_on_the_slop_fixture(self):
        script = os.path.join(SKILL, "scripts", "design_audit.py")
        slop = subprocess.run([sys.executable, script, "--src", os.path.join(FIXTURES, "slop"),
                               "--tokens", os.path.join(FIXTURES, "slop", "tokens.json"), "--strict"],
                              capture_output=True, text=True)
        self.assertEqual(slop.returncode, 1, slop.stderr)
        clean = subprocess.run([sys.executable, script, "--src", os.path.join(FIXTURES, "clean"),
                                "--tokens", os.path.join(FIXTURES, "clean", "tokens.json"), "--strict"],
                               capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0, clean.stderr)


if __name__ == "__main__":
    unittest.main()
