"""Gaps a real trial exposed in flutter-app-audit, each one pinned by a test."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
REPORT = (SKILL_DIR / "references" / "report.md").read_text(encoding="utf-8")


class RunOrderTest(unittest.TestCase):
    def test_lessons_is_a_numbered_step_not_a_note(self):
        self.assertIn("**0. Lessons.**", SKILL)
        self.assertLess(SKILL.index("**0. Lessons.**"), SKILL.index("**1. Scope"))

    def test_scope_is_recorded_before_anything_is_written(self):
        scope = SKILL.index("**1. Scope")
        detect = SKILL.index("**2. Detect")
        self.assertLess(scope, detect, "detect still runs before the scope is recorded")
        self.assertLess(SKILL.index("git status --short"), SKILL.index("detect.py --root"))

    def test_a_project_that_is_not_a_git_repository_has_a_fallback(self):
        self.assertIn("not a git repository", SKILL)
        self.assertIn("record the directory name and today's date", SKILL)


class ScratchTest(unittest.TestCase):
    def test_the_working_directory_is_named_once_and_gitignored(self):
        self.assertIn(".agent/app-audit/", SKILL)
        self.assertNotIn("`.audit/", SKILL, "the old scratch path is back")
        self.assertIn("Add `.agent/` to the project's `.gitignore`", SKILL)

    def test_a_finding_already_made_by_another_skill_is_cited_not_repeated(self):
        self.assertIn(".agent/page-doctor/", SKILL)
        self.assertIn("cite the other report instead of filing the same", SKILL)


class GatesTest(unittest.TestCase):
    def test_the_three_gates_are_ranked(self):
        self.assertIn("`analyze` and `test` are blocking", SKILL)
        self.assertIn("`format` is housekeeping", SKILL)
        self.assertIn("never decides the verdict on its own", REPORT)
        self.assertIn("failed blocking gate", REPORT)


class ScopeTest(unittest.TestCase):
    def test_house_rules_are_read_and_applied(self):
        for name in ("AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "docs/architecture.md"):
            self.assertIn(name, SKILL)
        self.assertIn("Those rules are checked, not your defaults", SKILL)

    def test_an_area_the_project_does_not_have_is_named(self):
        self.assertIn("not applicable", SKILL)
        self.assertIn("not applicable", REPORT)


if __name__ == "__main__":
    unittest.main()
