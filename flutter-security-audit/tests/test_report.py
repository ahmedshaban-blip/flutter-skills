"""The report: verdict rules, counting, the readable layer, and exit codes."""

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import catalog  # noqa: E402
import report as reporting  # noqa: E402
import scan  # noqa: E402
from project import Project  # noqa: E402

PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
PROFILES = list(catalog.PROFILES)


def summary(**counts):
    base = dict((key, 0) for key in ("critical", "high", "medium", "low", "info", "blocked", "skipped"))
    base.update(counts)
    return base


ALL_TOOLS = {"flutter": "present", "gitleaks": "present", "osv-scanner": "present",
             "apkleaks": "present", "semgrep": "present"}


def build(project, results=None, tools=None):
    return reporting.build(project, results or {}, PROFILES, tools or ALL_TOOLS)


class VerdictTest(unittest.TestCase):
    def test_critical_fails(self):
        self.assertEqual(reporting.verdict(summary(critical=1)), "FAIL")

    def test_high_fails(self):
        self.assertEqual(reporting.verdict(summary(high=1)), "FAIL")

    def test_medium_is_not_blocking(self):
        self.assertEqual(reporting.verdict(summary(medium=1)), "PASS WITH NON-BLOCKING ISSUES")

    def test_info_alone_is_not_blocking(self):
        self.assertEqual(reporting.verdict(summary(info=2)), "PASS WITH NON-BLOCKING ISSUES")

    def test_blocked_outranks_a_clean_run(self):
        self.assertEqual(reporting.verdict(summary(blocked=1)), "BLOCKED")

    def test_critical_outranks_blocked(self):
        self.assertEqual(reporting.verdict(summary(critical=1, blocked=2)), "FAIL")

    def test_nothing_at_all_is_a_pass(self):
        self.assertEqual(reporting.verdict(summary()), "PASS")


class ShapeTest(unittest.TestCase):
    def test_the_json_carries_every_contract_field(self):
        rep = build(CLEAN)
        for field in ("schema", "generated_at", "standard", "project", "tools", "coverage",
                      "verdict", "summary", "checks", "findings", "not_done"):
            self.assertIn(field, rep)
        self.assertEqual(rep["schema"], "flutter-security-audit/1")

    def test_every_catalogue_check_appears_once(self):
        rep = build(CLEAN)
        self.assertEqual([check["id"] for check in rep["checks"]], list(catalog.CHECKS))

    def test_a_skipped_profile_is_reported_as_skipped(self):
        rep = reporting.build(CLEAN, {}, ["MAS-L1"], ALL_TOOLS)
        statuses = dict((check["id"], check["status"]) for check in rep["checks"])
        self.assertEqual(statuses["RS-01"], "skipped")
        self.assertEqual(statuses["ST-01"], "pass")

    def test_a_missing_tool_blocks_the_checks_it_serves(self):
        rep = reporting.build(CLEAN, {}, PROFILES, {"gitleaks": "absent"})
        statuses = dict((check["id"], check["status"]) for check in rep["checks"])
        self.assertEqual(statuses["ST-02"], "blocked")
        self.assertEqual(rep["verdict"], "BLOCKED")

    def test_coverage_names_the_whole_catalogue(self):
        rep = build(CLEAN)
        self.assertEqual(rep["coverage"]["catalogue"], "full")
        self.assertEqual(rep["coverage"]["checks_total"], 50)
        self.assertEqual(len(rep["coverage"]["groups"]), 8)

    def test_findings_are_numbered_and_sorted_by_severity(self):
        rep = build(PLANTED, {"ST-01": [catalog.make("ST-01")], "RS-02": [catalog.make("RS-02")]})
        self.assertEqual([f["id"] for f in rep["findings"]], ["F-001", "F-002"])
        self.assertEqual(rep["findings"][0]["severity"], "Critical")


class MarkdownTest(unittest.TestCase):
    def test_the_readable_layer_opens_with_the_verdict(self):
        text = reporting.markdown(build(CLEAN))
        self.assertIn("**PASS**", text)

    def test_the_readable_layer_names_the_tool_that_blocked_a_check(self):
        text = reporting.markdown(build(CLEAN, tools={"gitleaks": "absent"}))
        self.assertIn("**BLOCKED**", text)
        self.assertIn("gitleaks is not installed", text)

    def test_the_readable_layer_states_what_was_not_done(self):
        text = reporting.markdown(build(CLEAN))
        self.assertIn("Not done", text)
        self.assertIn("dynamic analysis", text)

    def test_a_finding_shows_its_ids(self):
        text = reporting.markdown(build(PLANTED, {"ST-01": [catalog.make("ST-01")]}))
        for needle in ("MASVS-STORAGE-1", "MASWE-0004", "M1", "MAS-L1"):
            self.assertIn(needle, text)

    def test_the_coverage_line_states_what_ran(self):
        text = reporting.markdown(build(CLEAN))
        self.assertIn("of 50 checks ran across the 8 MASVS groups", text)

    def test_a_finding_row_says_how_many(self):
        text = reporting.markdown(build(PLANTED, {"ST-01": [catalog.make("ST-01"), catalog.make("ST-01")]}))
        self.assertIn("| ST-01 | finding | 2 findings |", text)


class ExitCodeTest(unittest.TestCase):
    def test_gate_on_critical_ignores_high(self):
        self.assertEqual(scan.exit_code({"findings": [1], "summary": summary(high=1)}, "critical"), 0)

    def test_gate_on_high_catches_high(self):
        self.assertEqual(scan.exit_code({"findings": [1], "summary": summary(high=1)}, "high"), 1)

    def test_gate_on_any_counts_a_blocked_check(self):
        self.assertEqual(scan.exit_code({"findings": [], "summary": summary(blocked=1)}, "any"), 1)

    def test_no_gate_never_fails(self):
        self.assertEqual(scan.exit_code({"findings": [1], "summary": summary(critical=3)}, "none"), 0)


if __name__ == "__main__":
    unittest.main()
