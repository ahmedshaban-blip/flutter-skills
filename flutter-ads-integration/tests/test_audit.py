"""Audit mode: the gate points at it, every case is there, and it never edits."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
AUDIT = SKILL_DIR / "references" / "audit.md"

GROUPS = [
    ("F", 4), ("P", 4), ("T", 4), ("R", 3), ("X", 6), ("S", 5),
    ("C", 5), ("V", 6), ("D", 4), ("N", 3), ("Y", 4),
]


def read(path):
    return path.read_text(encoding="utf-8")


class GateTest(unittest.TestCase):
    def test_the_gate_points_at_the_audit_cases(self):
        skill = read(SKILL)
        self.assertIn("references/audit.md", skill)
        self.assertIn("It **never edits code**", skill)

    def test_the_gate_names_all_three_scopes(self):
        self.assertIn("one named screen, several screens, or every screen", read(SKILL))


class CaseTest(unittest.TestCase):
    def test_every_group_and_case_is_present(self):
        body = read(AUDIT)
        for prefix, count in GROUPS:
            for number in range(1, count + 1):
                self.assertIn("| %s%d |" % (prefix, number), body, "%s%d is missing" % (prefix, number))

    def test_no_case_id_is_repeated(self):
        ids = re.findall(r"^\| ([A-Z]\d) \|", read(AUDIT), re.M)
        self.assertEqual(len(ids), len(set(ids)), "a case id is repeated")
        self.assertEqual(len(ids), sum(count for _, count in GROUPS))

    def test_the_eleven_groups_are_there(self):
        heads = re.findall(r"^### \d+\. (.+)$", read(AUDIT), re.M)
        self.assertEqual(len(heads), 11)
        for name in ("Formats", "Placement", "Timing", "Rewarded", "Failure",
                     "State and memory", "Privacy and consent",
                     "Configuration and versions", "Development safety",
                     "Networks", "Policy"):
            self.assertIn(name, heads)

    def test_every_format_is_listed(self):
        body = read(AUDIT)
        for fmt in ("banner", "interstitial", "rewarded interstitial", "native", "app open"):
            self.assertIn(fmt, body)


class ReportTest(unittest.TestCase):
    def test_a_line_has_the_four_parts(self):
        body = read(AUDIT)
        self.assertIn("PASS", body)
        self.assertIn("PROBLEM", body)
        self.assertIn("severity", body)
        self.assertIn("file:line", body)

    def test_severity_is_defined(self):
        body = read(AUDIT)
        for word in ("**Critical**", "**High**", "**Medium**", "**Low**"):
            self.assertIn(word, body)

    def test_it_asks_before_fixing(self):
        body = read(AUDIT)
        self.assertIn("fix these now?", body.lower())
        self.assertIn("never edits code", body.lower())
        self.assertIn("It does not fix, refactor, reformat", body)

    def test_it_does_not_guess_without_a_device(self):
        self.assertIn("not run, needs a device", read(AUDIT))

    def test_per_platform_runs_twice(self):
        self.assertIn("every case below runs twice", read(AUDIT))

    def test_an_empty_project_is_not_audited(self):
        self.assertIn("no ad code, say so and stop", read(AUDIT))


if __name__ == "__main__":
    unittest.main()
