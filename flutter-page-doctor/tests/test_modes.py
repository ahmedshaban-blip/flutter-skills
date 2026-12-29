"""Mode gate and report contract checks for flutter-page-doctor."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
REPORT = (ROOT / "references" / "report.md").read_text(encoding="utf-8")
WORKFLOW = SKILL.split("**0. Ask the two questions.**", 1)[1].split("**1. Trace the page.**", 1)[0]
TEMPLATE = REPORT.split("## The template", 1)[1].split("```", 2)[1]


class ModeGateTest(unittest.TestCase):
    def test_modes_are_first_and_never_inferred(self):
        choices = [WORKFLOW.index(name) for name in ("Audit only", "Fix only", "Audit then fix")]
        self.assertEqual(choices, sorted(choices))
        self.assertLess(choices[-1], WORKFLOW.index("*Measured or static?*"))
        self.assertIn("Always show all three choices", WORKFLOW)
        self.assertIn("even if the prompt hints at one", WORKFLOW)

    def test_default_is_recommended_and_does_not_repeat(self):
        self.assertIn("default and recommended choice", WORKFLOW)
        self.assertIn('"the default" or "default,"', WORKFLOW)
        self.assertIn("without asking the mode question again", WORKFLOW)

    def test_mode_semantics_stay_distinct(self):
        self.assertIn("Audit only means the full report and no edits", SKILL)
        self.assertIn("without a full audit or full report", SKILL)
        self.assertIn("Fix only, work only on the named or already-known problem, not the full checklist", SKILL)
        self.assertIn("provide the full report, then execute the fixes", SKILL)


class ReportContractTest(unittest.TestCase):
    def test_each_finding_has_five_fields(self):
        for field in ("Symptom:", "User sees:", "Cause:", "Location:", "Evidence:"):
            self.assertIn(field, TEMPLATE)

    def test_user_visible_field_is_plain_and_concrete(self):
        self.assertIn("without jargon or metric names", REPORT)
        self.assertIn("plain words, concrete moment and trigger", TEMPLATE)

    def test_impact_order_and_labels_remain(self):
        self.assertIn("impact, heaviest first", REPORT)
        self.assertIn("<measured|suspected-from-reading>", TEMPLATE)
        self.assertIn("Nothing is called `measured` in static mode", REPORT)

    def test_severity_and_score_rules_remain(self):
        self.assertIn("Critical 1.0, High 0.5, Medium 0.2, Low 0.1", REPORT)
        self.assertIn("A score without this arithmetic is not allowed", REPORT)
        self.assertIn("| Critical | A crash, wrong data", REPORT)


if __name__ == "__main__":
    unittest.main()
