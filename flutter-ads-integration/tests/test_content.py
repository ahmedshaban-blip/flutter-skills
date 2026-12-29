"""The mode gate, the platform choice, and the order of the steps."""

import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"


def read(path):
    return path.read_text(encoding="utf-8")


class ModeGateTest(unittest.TestCase):
    def test_the_gate_opens_the_skill(self):
        skill = read(SKILL)
        gate = skill.index("## Step 0 - Mode, before anything else")
        self.assertLess(gate, skill.index("## Step 1"), "a step precedes the gate")
        self.assertTrue("Nothing comes before this question" in skill)

    def test_both_modes_are_named(self):
        skill = read(SKILL)
        self.assertTrue("**Integration mode" in skill)
        self.assertTrue("**Audit mode" in skill)

    def test_audit_points_at_its_cases_and_never_edits(self):
        skill = read(SKILL)
        self.assertTrue("references/audit.md" in skill, "the gate does not link audit.md")
        self.assertTrue("It **never edits code**" in skill)

    def test_audit_never_runs_on_an_empty_project(self):
        skill = read(SKILL)
        self.assertTrue("already has ads" in skill)
        self.assertTrue("Audit mode never runs on a project with no ads" in skill)

    def test_audit_scope_is_asked(self):
        self.assertTrue("one named screen, several screens, or every screen" in read(SKILL))


class PlatformTest(unittest.TestCase):
    def test_the_platform_choice_comes_before_discover(self):
        skill = read(SKILL)
        self.assertTrue("## Step 1 - Platform, before the rest" in skill)
        self.assertLess(skill.index("## Step 1 - Platform"), skill.index("## Step 4 - Discover"))

    def test_all_three_platforms_are_offered(self):
        skill = read(SKILL)
        self.assertTrue("**Android, iOS, Web.**" in skill)
        self.assertTrue("one or several answers" in skill)

    def test_nothing_starts_before_the_answer(self):
        skill = read(SKILL)
        self.assertTrue("Nothing starts until he answers" in skill)
        self.assertTrue("then the platform choice" in skill)

    def test_desktop_is_out(self):
        skill = read(SKILL)
        self.assertTrue("Desktop is out of scope" in skill)
        self.assertTrue("Windows, macOS or Linux ad code" in skill)


class StageTest(unittest.TestCase):
    def test_every_step_in_order(self):
        skill = read(SKILL)
        heads = ["## Step 1 - Platform", "## Step 2 - Network", "## Step 3 - Ad intensity",
                 "## Step 4 - Discover", "## Step 5 - Interview", "## Step 6 - Plan",
                 "## Step 7 - Execute", "## Step 8 - Verify and summarize"]
        positions = [skill.index(h) for h in heads]
        self.assertEqual(positions, sorted(positions))

    def test_questions_come_before_code(self):
        skill = read(SKILL)
        self.assertTrue("Ask all questions **before writing any code**" in skill)
        self.assertTrue("wait for explicit approval" in skill)
        self.assertTrue("never remove an existing dependency" in skill.lower())


if __name__ == "__main__":
    unittest.main()
