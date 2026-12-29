"""The tool entry: every missing tool blocks its checks, a failed install changes nothing,
and a run with nothing in scope stops instead of writing a hollow report."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import catalog  # noqa: E402
import report as reporting  # noqa: E402
import scan  # noqa: E402
import tools as tooling  # noqa: E402
from project import Project  # noqa: E402

CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
PROFILES = list(catalog.PROFILES)
ALL_PRESENT = dict((tool["name"], "present") for tool in tooling.TOOLS)
NONE_PRESENT = dict((tool["name"], "absent") for tool in tooling.TOOLS)


def run(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        with contextlib.redirect_stderr(io.StringIO()):
            return scan.main(argv)


def statuses(rep):
    return dict((check["id"], check["status"]) for check in rep["checks"])


class EveryToolBlocksItsChecks(unittest.TestCase):
    def test_one_missing_tool_blocks_the_checks_it_serves(self):
        rep = reporting.build(CLEAN, {}, PROFILES, dict(ALL_PRESENT, gitleaks="absent"))
        rows = statuses(rep)
        self.assertEqual(rows["ST-02"], "blocked")
        self.assertEqual(rows["ST-01"], "blocked")
        self.assertEqual(rep["verdict"], "BLOCKED")

    def test_no_tools_at_all_is_blocked_and_never_pass(self):
        rep = reporting.build(CLEAN, {}, PROFILES, NONE_PRESENT)
        rows = statuses(rep)
        for check_id in ("ST-01", "ST-02", "ST-06", "NW-01", "PL-03", "CD-03"):
            self.assertEqual(rows[check_id], "blocked", check_id)
        self.assertNotEqual(rep["verdict"], "PASS")
        self.assertEqual(rep["verdict"], "BLOCKED")

    def test_the_reason_names_the_missing_tool(self):
        rep = reporting.build(CLEAN, {}, PROFILES, NONE_PRESENT)
        reasons = dict((check["id"], check["reason"] or "") for check in rep["checks"])
        self.assertIn("osv-scanner", reasons["CD-03"])
        self.assertIn("semgrep", reasons["NW-01"])
        self.assertIn("gitleaks", reasons["ST-02"])

    def test_a_finding_is_never_hidden_by_a_missing_tool(self):
        rep = reporting.build(PLANTED, {"ST-01": [catalog.make("ST-01")]}, PROFILES, NONE_PRESENT)
        rows = dict((check["id"], check) for check in rep["checks"])
        self.assertEqual(rows["ST-01"]["status"], "finding")
        self.assertIn("gitleaks", rows["ST-01"]["second_opinion_missing"])
        self.assertTrue(rep["findings"])

    def test_present_tools_leave_the_checks_alone(self):
        rep = reporting.build(CLEAN, {}, PROFILES, ALL_PRESENT)
        self.assertEqual(statuses(rep)["ST-02"], "pass")
        self.assertEqual(rep["verdict"], "PASS")


class FailedInstall(unittest.TestCase):
    def test_an_install_that_did_not_take_leaves_the_checks_blocked(self):
        # An install changes nothing until detection finds the tool.
        with mock.patch.object(tooling.shutil, "which", return_value=None):
            state = tooling.detect()
        self.assertEqual(state["gitleaks"], "absent")
        rep = reporting.build(CLEAN, {}, PROFILES, state)
        self.assertEqual(statuses(rep)["ST-02"], "blocked")
        self.assertNotEqual(rep["verdict"], "PASS")

    def test_detection_is_the_only_evidence(self):
        with mock.patch.object(tooling.shutil, "which", return_value="/usr/bin/gitleaks"):
            self.assertEqual(tooling.detect()["gitleaks"], "present")

    def test_the_skill_says_to_check_again_after_an_install(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("scripts/scan.py tools --root .` again", text)
        self.assertIn("a check is never reported as run because an install was attempted", text)


class StopInsteadOfPretending(unittest.TestCase):
    def test_nothing_in_scope_means_no_report(self):
        rep = {"checks": [{"id": "ST-01", "status": "blocked"}, {"id": "RS-01", "status": "skipped"}]}
        self.assertTrue(reporting.nothing_could_run(rep))

    def test_one_runnable_check_is_enough_to_report(self):
        rep = {"checks": [{"id": "ST-01", "status": "blocked"}, {"id": "ST-03", "status": "pass"}]}
        self.assertFalse(reporting.nothing_could_run(rep))

    def test_the_cli_exits_two_and_writes_no_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            with mock.patch.object(scan.reporting, "nothing_could_run", return_value=True):
                code = run(["run", "--root", str(SKILL_DIR / "tests" / "fixtures" / "clean"),
                            "--out", str(out)])
            self.assertEqual(code, 2)
            self.assertFalse(out.exists())

    def test_the_skill_names_the_threshold(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("If nothing in scope can run", text)


class DocumentedExitCodes(unittest.TestCase):
    def test_a_missing_tool_is_not_exit_two(self):
        gate = (SKILL_DIR / "references" / "gate.md").read_text(encoding="utf-8")
        self.assertIn("A missing tool is not exit 2", gate)
        self.assertIn("trips `--fail-on any`", gate)

    def test_the_code_still_exits_two_when_the_audit_cannot_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = run(["run", "--root", tmp, "--out", str(Path(tmp) / "r.json")])
        self.assertEqual(code, 2)

    def test_a_blocked_run_trips_fail_on_any(self):
        self.assertEqual(scan.exit_code({"findings": [], "summary": {"blocked": 1}}, "any"), 1)
        self.assertEqual(scan.exit_code({"findings": [], "summary": {"blocked": 1}}, "none"), 0)


if __name__ == "__main__":
    unittest.main()
