"""The rules this skill exists for: scored dimensions, the top five, the five
fields, the OWASP mapping, and the audit domains he asked for by name."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
WEIGHT = re.compile(r"^\| ([A-Za-z][^|]*) \| ([\d.]+) \|$", re.M)
DOMAINS = {
    "security.md": ["OWASP", "M9", "secret_candidates"],
    "dependencies.md": ["advis", "licence", "git:"],
    "localization.md": ["missing", "hardcoded"],
    "size.md": ["tree shaking", "font", "assets"],
    "release.md": ["signing", "keystore", "workflow"],
    "store.md": ["data safety", "privacy manifest", "permission"],
    "data.md": ["backup", "restore", "migration"],
    "quality.md": ["Maintainability", "Code quality", "Duplication", "Dead code"],
    "performance.md": ["N+1", "index", "unbounded"],
}


def read(path):
    return path.read_text(encoding="utf-8")


def weights():
    body = read(REF_DIR / "report.md")
    section = body.split("## The score", 1)[1].split("## Top five", 1)[0]
    return {name.strip(): float(value) for name, value in WEIGHT.findall(section)}


class ScoringTest(unittest.TestCase):
    def test_eight_dimensions_sum_to_ten(self):
        found = weights()
        self.assertEqual(len(found), 8, found)
        self.assertAlmostEqual(sum(found.values()), 10.0, places=3)

    def test_maintainability_and_code_quality_are_scored(self):
        found = weights()
        self.assertIn("Maintainability", found)
        self.assertIn("Code quality", found)

    def test_the_deductions_are_stated(self):
        body = read(REF_DIR / "report.md")
        for number in ("3.0", "2.0", "1.0", "0.4"):
            self.assertIn(number, body)
        self.assertIn("deducts half", body)
        self.assertIn("Overall = the sum", body)

    def test_the_template_prints_the_scores_and_the_top_five(self):
        template = read(REF_DIR / "report.md")
        self.assertIn("Scores: correctness", template)
        self.assertIn("Overall:", template)
        self.assertIn("Top five:", template)


class ReportShapeTest(unittest.TestCase):
    def test_the_five_fields(self):
        body = read(REF_DIR / "report.md")
        for field in ("**Symptom**", "**User sees**", "**Cause**", "**Location**", "**Evidence**"):
            self.assertIn(field, body)

    def test_the_top_five_rules(self):
        body = read(REF_DIR / "report.md")
        self.assertIn("## Top five", body)
        self.assertIn("Five lines, or fewer", body)
        self.assertIn("ranked by severity", body)

    def test_the_fix_prompt_is_one_short_block(self):
        body = read(REF_DIR / "report.md")
        self.assertIn("four sentences at most", body)
        self.assertIn("no repeated template", body)
        self.assertEqual(body.count("Fix: <outcome>"), 1)

    def test_impact_order_not_area_order(self):
        self.assertIn("Heaviest first, across areas", read(REF_DIR / "report.md"))


class DomainTest(unittest.TestCase):
    def test_every_domain_has_its_cases(self):
        for name, needles in DOMAINS.items():
            body = read(REF_DIR / name)
            for needle in needles:
                self.assertIn(needle, body, "%s is missing %s" % (name, needle))

    def test_owasp_categories_are_complete(self):
        body = read(REF_DIR / "security.md")
        for number in range(1, 11):
            self.assertIn("| M%d |" % number, body)

    def test_every_finding_carries_owasp_on_security(self):
        self.assertIn("OWASP M", read(REF_DIR / "security.md"))

    def test_code_quality_asks_for_a_method_not_a_vibe(self):
        body = read(REF_DIR / "quality.md")
        self.assertIn("with a method each", body)
        self.assertIn("never an impression", body)

    def test_the_skill_keeps_its_two_standing_rules(self):
        body = read(SKILL)
        self.assertIn("No mode question", body)
        self.assertIn("only when he asks", body)


if __name__ == "__main__":
    unittest.main()
