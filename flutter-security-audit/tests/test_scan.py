"""The CLI: the two commands, the four exit codes, and the files it writes."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import scan  # noqa: E402

FIXTURES = SKILL_DIR / "tests" / "fixtures"


def run(argv):
    with contextlib.redirect_stdout(io.StringIO()) as sink:
        code = scan.main(argv)
    return code, sink.getvalue()


class RunTest(unittest.TestCase):
    def test_the_planted_fixture_fails_and_writes_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code, printed = run(["run", "--root", str(FIXTURES / "planted"), "--out", str(out)])
            self.assertEqual(code, 1)
            self.assertTrue(out.exists())
            self.assertTrue(out.with_suffix(".md").exists())
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["verdict"], "FAIL")
            self.assertIn("FAIL:", printed)

    def test_the_clean_twin_has_no_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code, _ = run(["run", "--root", str(FIXTURES / "clean"), "--out", str(out)])
            self.assertEqual(code, 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["findings"], [])
            # Every check a missing tool serves is blocked, so a clean run without the
            # tools is BLOCKED, never PASS.
            self.assertEqual(data["verdict"], "BLOCKED")
            blocked = [check["id"] for check in data["checks"] if check["status"] == "blocked"]
            self.assertEqual(sorted(blocked), ["CD-03", "NW-01", "PL-03", "ST-01", "ST-02", "ST-06"])

    def test_the_clean_twin_passes_when_every_tool_is_present(self):
        import tools as tooling
        present = dict((tool["name"], "present") for tool in tooling.TOOLS)
        original_detect = tooling.detect
        original_osv = scan.RUNNERS["CD-03"]
        tooling.detect = lambda: present
        scan.RUNNERS["CD-03"] = lambda project: []
        try:
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "report.json"
                code, _ = run(["run", "--root", str(FIXTURES / "clean"), "--out", str(out)])
                data = json.loads(out.read_text(encoding="utf-8"))
        finally:
            tooling.detect = original_detect
            scan.RUNNERS["CD-03"] = original_osv
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(code, 0)

    def test_a_directory_that_is_not_a_flutter_project_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run(["run", "--root", tmp, "--out", str(Path(tmp) / "r.json")])
            self.assertEqual(code, 2)

    def test_an_unknown_profile_exits_three(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run(["run", "--root", str(FIXTURES / "clean"), "--out", str(Path(tmp) / "r.json"),
                           "--profiles", "MAS-L9"])
            self.assertEqual(code, 3)

    def test_a_missing_directory_exits_two(self):
        code, _ = run(["run", "--root", "/nope/nothing/here", "--out", "/tmp/r.json"])
        self.assertEqual(code, 2)

    def test_json_only_writes_one_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code, _ = run(["run", "--root", str(FIXTURES / "clean"), "--out", str(out), "--format", "json"])
            self.assertEqual(code, 0)
            self.assertTrue(out.exists())
            self.assertFalse(out.with_suffix(".md").exists())

    def test_the_default_json_is_compact_and_pretty_is_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            compact = Path(tmp) / "compact.json"
            pretty = Path(tmp) / "pretty.json"
            run(["run", "--root", str(FIXTURES / "planted"), "--out", str(compact), "--format", "json"])
            run(["run", "--root", str(FIXTURES / "planted"), "--out", str(pretty), "--format", "json",
                 "--pretty"])
            self.assertLess(compact.stat().st_size, pretty.stat().st_size)
            self.assertEqual(compact.read_text(encoding="utf-8").count("\n"), 1)

    def test_narrowing_the_profiles_skips_the_resilience_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code, _ = run(["run", "--root", str(FIXTURES / "planted"), "--out", str(out),
                           "--profiles", "MAS-L1,MAS-L2"])
            self.assertEqual(code, 1)
            data = json.loads(out.read_text(encoding="utf-8"))
            statuses = dict((check["id"], check["status"]) for check in data["checks"])
            self.assertEqual(statuses["RS-01"], "skipped")
            self.assertNotIn("RS-01", [finding["check"] for finding in data["findings"]])


class ToolsCommandTest(unittest.TestCase):
    def test_tools_prints_the_missing_list_and_installs_nothing(self):
        code, printed = run(["tools", "--root", str(FIXTURES / "clean")])
        self.assertEqual(code, 0)
        self.assertIn("Nothing is installed", printed)


if __name__ == "__main__":
    unittest.main()
