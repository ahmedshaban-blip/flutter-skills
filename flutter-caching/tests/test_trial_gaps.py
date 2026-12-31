"""Gaps a real trial exposed in flutter-caching, each one pinned by a test."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
DECISIONS = (ROOT / "references" / "decisions.md").read_text(encoding="utf-8")


class PromiseTest(unittest.TestCase):
    def test_the_project_can_answer_the_promise_question(self):
        self.assertIn("The project answers it too", SKILL)
        self.assertIn("already falls back to a stored copy", SKILL)

    def test_an_unattended_run_has_a_default(self):
        self.assertIn("When nobody can answer and the project does not say", SKILL)
        self.assertIn("the answer was the skill's own", SKILL)


class ExistingCacheTest(unittest.TestCase):
    def test_an_already_cached_screen_is_routed_to_the_review_path(self):
        self.assertIn("the job is a review of that cache, not a new one", SKILL)
        self.assertIn("Changing a cache that already exists", SKILL)
        self.assertIn("A screen that is already cached is a normal result", SKILL)

    def test_the_finish_line_covers_a_review(self):
        self.assertIn("was reviewed against \"Changing a cache that already exists\" rather than rebuilt",
                      DECISIONS)


class FreshnessTest(unittest.TestCase):
    def test_a_key_that_carries_the_period_owes_no_ttl(self):
        self.assertIn("freshness is structural", SKILL)
        self.assertIn("no TTL to owe", SKILL)


class InventoryTest(unittest.TestCase):
    def test_a_fixture_or_a_documented_shape_counts_as_a_measurement(self):
        self.assertIn("a fixture the tests already carry", SKILL)
        self.assertIn("the response shape the endpoint documents", SKILL)
        self.assertIn("Name which one you used", SKILL)


class NoAccountsTest(unittest.TestCase):
    def test_the_verification_has_a_substitute_without_accounts(self):
        self.assertIn("in an app with no accounts, clear the store", SKILL)
        self.assertIn("the store clear is the substitute", DECISIONS)


class HouseRulesTest(unittest.TestCase):
    def test_the_project_rules_are_read_before_the_trace(self):
        self.assertIn("AGENTS.md", SKILL)
        self.assertLess(SKILL.index("Read the project's own rules first"), SKILL.index("**2. Inventory"))

    def test_the_working_directory_is_gitignored(self):
        self.assertIn("Add `.agent/` to the project's `.gitignore`", SKILL)

    def test_a_report_from_another_skill_is_cited_not_repeated(self):
        self.assertIn(".agent/app-audit/", SKILL)
        self.assertIn("cite the other report instead of filing the same", SKILL)


if __name__ == "__main__":
    unittest.main()
