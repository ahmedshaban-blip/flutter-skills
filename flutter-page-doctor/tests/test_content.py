"""Content checks: every rule this skill promises, and where it lives."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
SNIPPET = re.compile(r"```dart\n(.*?)```", re.S)


def read(path):
    return path.read_text(encoding="utf-8")


class QuestionTest(unittest.TestCase):
    def test_both_questions_exist_in_order(self):
        skill = read(SKILL)
        first = skill.index("Audit only", skill.index("**0. Ask the two questions.**"))
        second = skill.index("*Measured or static?*")
        self.assertLess(first, second)

    def test_the_skip_rule_is_stated(self):
        skill = read(SKILL)
        self.assertTrue(all(text in skill for text in (
            "Always show all three choices", 'If he answers "the default" or "default,"',
            "prompt already answers it", "say in one line what you read and from where")))

    def test_no_device_means_static(self):
        self.assertIn("continue static", read(SKILL))

class LabelTest(unittest.TestCase):
    def test_every_finding_is_labelled(self):
        skill = read(SKILL)
        self.assertIn("`measured` or `suspected-from-reading`", skill)

    def test_static_mode_claims_no_measurement(self):
        self.assertIn("In static mode nothing is measured", read(SKILL))
        self.assertIn("Do not estimate a number", read(REF_DIR / "performance.md"))

    def test_measured_needs_four_parts(self):
        body = read(REF_DIR / "performance.md")
        self.assertIn("the tool, the interaction, the number, and the device", body)
        self.assertIn("A number missing any of the four is not a measurement", body)


class RebuildTest(unittest.TestCase):
    def test_a_number_needs_a_measurement(self):
        self.assertIn("suspected rebuild", read(SKILL))
        self.assertIn("No \"probably 40 rebuilds\"", read(REF_DIR / "performance.md"))

    def test_the_template_never_defaults_to_a_number(self):
        template = read(REF_DIR / "report.md").split("## The template")[1].split("```")[1]
        self.assertIn("measured: tool", template)
        self.assertIn("suspected-from-reading: why no number exists", template)
        self.assertNotRegex(template, r"rebuilds: \d")


class LocalizationTest(unittest.TestCase):
    def test_it_is_a_choice_not_a_defect(self):
        self.assertIn("Localization is a choice, not a defect", read(SKILL))
        report = read(REF_DIR / "report.md")
        self.assertIn("Never fix localization unasked", report)
        self.assertIn("the option to leave the project exactly as it is", report)
        self.assertIn("a line for his answer", report)

    def test_it_does_not_score_silently(self):
        self.assertIn("does not lower the score unless", read(REF_DIR / "report.md"))
        self.assertIn("That goes to the localization choice", read(REF_DIR / "review-checks.md"))


class ScoreTest(unittest.TestCase):
    def test_weights_add_to_ten(self):
        report = read(REF_DIR / "report.md")
        weights = [float(w) for w in re.findall(r"\| (?:Performance|Layout and design|Architecture and state|Accessibility and focus|Clean code) \| ([\d.]+) \|", report)]
        self.assertEqual(len(weights), 5)
        self.assertAlmostEqual(sum(weights), 10.0)

    def test_deductions_are_defined(self):
        report = read(REF_DIR / "report.md")
        self.assertIn("Critical 1.0, High 0.5, Medium 0.2, Low 0.1", report)
        self.assertIn("Critical 0.5, High 0.25, Medium 0.1, Low 0.05", report)
        self.assertIn("A score without this arithmetic is not allowed", report)

    def test_severity_has_definitions(self):
        report = read(REF_DIR / "report.md")
        for phrase in ("A crash, wrong data", "A visible break", "costs frames or maintenance", "Style, naming, structure"):
            self.assertIn(phrase, report)


class ThresholdTest(unittest.TestCase):
    def test_sixty_lines_everywhere(self):
        self.assertIn("over 60 lines", read(REF_DIR / "review-checks.md"))
        self.assertIn("(flag at 60)", read(REF_DIR / "report.md"))

    def test_no_other_build_threshold(self):
        for page in [SKILL] + sorted(REF_DIR.glob("*.md")):
            body = read(page)
            self.assertNotIn("80 lines", body, page.name)
            self.assertNotIn("100 lines", body, page.name)


class OrderTest(unittest.TestCase):
    def test_findings_are_reported_by_impact(self):
        self.assertIn("findings ordered by impact", read(SKILL))


class AreaTest(unittest.TestCase):
    def test_architecture_checks_are_real(self):
        body = read(REF_DIR / "review-checks.md")
        for heading in ("Layer boundaries", "Dependency direction", "Single source of truth",
                        "Data transformation", "State placement"):
            self.assertIn(heading, body)
        self.assertIn("Proposing a new architecture is not part of a review", body)

    def test_focus_checks_are_real(self):
        body = read(REF_DIR / "review-checks.md")
        for phrase in ("Keyboard traversal order", "does not trap focus", "visible focus ring"):
            self.assertIn(phrase, body)

    def test_stream_checks_are_real(self):
        body = read(REF_DIR / "review-checks.md")
        for phrase in ("`StreamSubscription` not cancelled", "new stream starts on every build",
                       "broadcast listener added and never removed"):
            self.assertIn(phrase, body)


class CostTest(unittest.TestCase):
    def test_the_trace_is_written_once(self):
        skill = read(SKILL)
        self.assertIn("rg -n", skill)
        for page in sorted(REF_DIR.glob("*.md")):
            self.assertNotIn("rg -n", read(page), "%s restates the trace" % page.name)
        self.assertIn("it is in `SKILL.md` step 1", read(REF_DIR / "review-checks.md"))

    def test_one_short_snippet_per_reference(self):
        for page in sorted(REF_DIR.glob("*.md")):
            blocks = SNIPPET.findall(read(page))
            self.assertLessEqual(len(blocks), 1, "%s has %d dart snippets" % (page.name, len(blocks)))
            for block in blocks:
                self.assertLessEqual(len(block.splitlines()), 18, page.name)

    def test_the_report_template_is_bounded(self):
        template = read(REF_DIR / "report.md").split("## The template")[1].split("```")[1]
        self.assertLessEqual(len(template.strip().splitlines()), 18)


if __name__ == "__main__":
    unittest.main()
