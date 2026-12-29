"""Placement discovery: cheap by rule, one line per screen, approved first."""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
PLACE = SKILL_DIR / "references" / "placement.md"


def read(path):
    return path.read_text(encoding="utf-8")


class CostTest(unittest.TestCase):
    def test_the_inventory_never_reads_files(self):
        body = read(PLACE)
        self.assertTrue("Inventory from the tree and the routes" in body)
        self.assertTrue("No full-file reads" in body)

    def test_the_skip_list_is_there(self):
        body = read(PLACE)
        for item in ("tests", "generated", "models", "l10n"):
            self.assertTrue(item in body, "the skip list is missing %s" % item)

    def test_there_is_one_pass(self):
        body = read(PLACE)
        self.assertTrue("**Once.**" in body)
        self.assertTrue("No second pass" in body)

    def test_there_is_a_line_cap(self):
        self.assertTrue("about 40 lines each" in read(PLACE))


class RuleTest(unittest.TestCase):
    def test_each_format_rule_is_stated(self):
        body = read(PLACE)
        for phrase in ("something real to pay for", "natural break", "never at app launch",
                       "stable space", "ad-shaped item", "cold start only"):
            self.assertTrue(phrase in body.lower(), "missing rule: %s" % phrase)

    def test_the_never_list_is_complete(self):
        body = read(PLACE)
        for phrase in ("first run", "data-entry", "operation in progress"):
            self.assertTrue(phrase in body, "missing exclusion: %s" % phrase)

    def test_sign_in_depends_on_the_level(self):
        body = read(PLACE)
        self.assertTrue("Sign-up, sign-in and settings" in body)
        self.assertTrue("the rule and its conditions live in `intensity.md`" in body)


class ProposalTest(unittest.TestCase):
    def test_the_table_has_three_columns(self):
        body = read(PLACE)
        self.assertTrue("| Screen | Ad type | When it shows |" in body)
        self.assertTrue("after the user finishes the level and taps Next" in body)

    def test_a_rewarded_row_names_the_reward(self):
        self.assertTrue("the reward is the hint itself" in read(PLACE))

    def test_it_stays_terse(self):
        body = read(PLACE)
        self.assertTrue("read in one glance, not a report" in body)

    def test_skipped_screens_are_shown(self):
        self.assertTrue("screens deliberately left without ads and the reason" in read(PLACE))

    def test_it_waits_for_approval(self):
        body = read(PLACE)
        self.assertTrue("**Wait for approval.**" in body)
        self.assertTrue("No ad code is written before he approves" in body)

    def test_the_skill_requires_it(self):
        skill = read(SKILL)
        self.assertTrue("placement.md" in skill)
        self.assertTrue("no ad code before the placement proposal is approved" in skill.lower())
        self.assertTrue("### 3b. Placement discovery" in skill)


if __name__ == "__main__":
    unittest.main()
