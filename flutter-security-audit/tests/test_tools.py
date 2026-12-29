"""Tool detection: what is present, what is missing, and what it would add."""

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import tools as tooling  # noqa: E402


class DetectTest(unittest.TestCase):
    def test_every_tool_is_reported_present_or_absent(self):
        state = tooling.detect()
        self.assertEqual(sorted(state), sorted(tool["name"] for tool in tooling.TOOLS))
        for value in state.values():
            self.assertIn(value, ("present", "absent"))

    def test_nothing_is_present_when_path_is_empty(self):
        original = tooling.shutil.which
        tooling.shutil.which = lambda name: None
        try:
            state = tooling.detect()
        finally:
            tooling.shutil.which = original
        self.assertEqual(set(state.values()), {"absent"})

    def test_the_proposal_carries_an_install_line_and_a_page(self):
        original = tooling.shutil.which
        tooling.shutil.which = lambda name: None
        try:
            missing = tooling.proposal(tooling.detect())
        finally:
            tooling.shutil.which = original
        self.assertEqual(len(missing), len(tooling.TOOLS))
        for item in missing:
            self.assertTrue(item["install"])
            self.assertTrue(item["page"].startswith("https://"))
            self.assertTrue(item["cannot"])

    def test_a_present_tool_is_not_proposed(self):
        original = tooling.shutil.which
        tooling.shutil.which = lambda name: "/usr/bin/%s" % name
        try:
            self.assertEqual(tooling.proposal(tooling.detect()), [])
        finally:
            tooling.shutil.which = original

    def test_the_report_says_it_installs_nothing(self):
        data = tooling.report(Path("."))
        self.assertIn("Nothing is installed", data["note"])
        self.assertEqual(data["bundled_scanner"], "present")

    def test_semgrep_is_labelled_as_no_dart_coverage(self):
        semgrep = [tool for tool in tooling.TOOLS if tool["name"] == "semgrep"][0]
        self.assertIn("Dart", semgrep["cannot"])


if __name__ == "__main__":
    unittest.main()
