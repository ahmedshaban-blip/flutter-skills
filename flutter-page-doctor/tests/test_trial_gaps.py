"""Gaps a real trial exposed in flutter-page-doctor, each one pinned by a test."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
REPORT = (ROOT / "references" / "report.md").read_text(encoding="utf-8")
CHECKS = (ROOT / "references" / "review-checks.md").read_text(encoding="utf-8")


class UnattendedRunTest(unittest.TestCase):
    def test_the_two_questions_have_an_answer_when_nobody_is_there(self):
        self.assertIn("When nobody can answer", SKILL)
        self.assertIn("take *Audit then fix* and static", SKILL)
        self.assertIn("never put words in his mouth", SKILL)


class HouseRulesTest(unittest.TestCase):
    def test_the_project_rules_are_read_before_the_trace(self):
        for name in ("AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "docs/architecture.md"):
            self.assertIn(name, SKILL)
        self.assertLess(SKILL.index("Read the project's own rules first"),
                        SKILL.index("Record every hop as `file:line`"))
        self.assertIn("Those rules win over your defaults", SKILL)


class StatePlacementTest(unittest.TestCase):
    def test_a_widget_owning_app_state_is_a_finding(self):
        self.assertIn("a clock, a ticker, a `Timer`, a `WidgetsBindingObserver`", CHECKS)
        self.assertIn("where the project keeps state in a cubit", CHECKS)

    def test_a_fix_may_not_move_state_into_a_widget(self):
        self.assertIn("A fix that moves app state out of the project's state class and into a widget is not a fix", SKILL)
        self.assertIn("A fix that moves one of these into a widget is a new finding, not a fix", CHECKS)


class CountingTest(unittest.TestCase):
    def test_the_line_count_comes_from_a_command(self):
        self.assertIn("counted with the command below", REPORT)
        self.assertIn("awk '/Widget build", REPORT)
        self.assertIn("The number comes from a command, never from reading the file", REPORT)

    def test_the_self_check_names_the_command(self):
        self.assertIn("the number came from the command above", REPORT)


class StaticModeTest(unittest.TestCase):
    def test_an_invisible_fix_is_proven_with_a_test_when_it_can_be(self):
        self.assertIn("still provable when a test can assert the property it changes", SKILL)
        self.assertIn("a `SafeArea` in the tree", SKILL)

    def test_only_a_render_can_stop_a_fix(self):
        self.assertIn("Leave a fix undone only when nothing but a render can settle it", SKILL)
        self.assertIn("which property could not be asserted", SKILL)

    def test_the_fix_is_re_read_against_the_checklist(self):
        self.assertIn("re-read [review-checks.md](references/review-checks.md) against the changed code", SKILL)


class LocalizationTest(unittest.TestCase):
    def test_a_page_with_nothing_to_change_is_not_asked_about(self):
        self.assertIn("Localization: not an issue here", REPORT)
        self.assertIn("A question whose answer cannot change anything is not asked", REPORT)


class ScratchTest(unittest.TestCase):
    def test_the_working_directory_is_gitignored(self):
        self.assertIn("`.agent/` is gitignored in the project", SKILL)

    def test_a_report_from_another_skill_is_cited_not_repeated(self):
        self.assertIn(".agent/app-audit/", SKILL)
        self.assertIn("cite the other report instead of filing the same", SKILL)


if __name__ == "__main__":
    unittest.main()
