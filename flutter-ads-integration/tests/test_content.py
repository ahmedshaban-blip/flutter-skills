"""Content checks: every rule this skill promises, and where it lives."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
EXAMPLES = SKILL_DIR / "examples"
SNIPPET = re.compile(r"```dart\n(.*?)```", re.S)
def read(path):
    return path.read_text(encoding="utf-8")


def example(name):
    return read(EXAMPLES / name)


class ModeGateTest(unittest.TestCase):
    def test_the_gate_is_the_first_step(self):
        skill = read(SKILL)
        gate = skill.index("## Step 0 - Mode, before anything else")
        self.assertLess(gate, skill.index("## Step 1 - Discover"))
        before = skill[:gate]
        self.assertNotIn("## Step 1", before)
        self.assertNotIn("## Step 2", before)
        self.assertIn("Nothing comes before this question", skill)

    def test_both_modes_are_named(self):
        skill = read(SKILL)
        self.assertIn("**Integration mode", skill)
        self.assertIn("**Audit mode", skill)

    def test_audit_never_runs_on_an_empty_project(self):
        skill = read(SKILL)
        self.assertIn("already has ads", skill)
        self.assertIn("Audit mode never runs on a project with no ads", skill)

    def test_audit_scope_is_asked(self):
        self.assertIn("one named screen, several screens, or every screen", read(SKILL))


class StageTest(unittest.TestCase):
    def test_five_steps_in_order(self):
        skill = read(SKILL)
        heads = ["## Step 1 - Discover", "## Step 2 - Interview", "## Step 3 - Plan",
                 "## Step 4 - Execute", "## Step 5 - Verify and summarize"]
        positions = [skill.index(h) for h in heads]
        self.assertEqual(positions, sorted(positions))

    def test_questions_come_before_code(self):
        skill = read(SKILL)
        self.assertIn("Ask all questions **before writing any code**", skill)
        self.assertIn("wait for explicit approval", skill)
        self.assertIn("Never remove an existing dependency", skill)


class FormatTest(unittest.TestCase):
    def rows(self):
        body = read(REF_DIR / "formats.md")
        table = body.split("## One method per format")[1].split("## Load failure")[0]
        return [line for line in table.splitlines() if line.startswith("| ") and "---" not in line][1:]

    def test_one_method_per_format_and_no_sharing(self):
        names = []
        for line in self.rows():
            cells = [cell for cell in line.split("|")[1:-1]]
            self.assertEqual(len(cells), 4, line)
            found = re.findall(r"`((?:load|show|is)[A-Z]\w+)", cells[1] + cells[2] + cells[3])
            self.assertTrue(found, line)
            names.extend(found)
        self.assertEqual(len(self.rows()), 5)
        self.assertEqual(len(names), len(set(names)), "a method name is shared: %s" % names)

    def test_the_rewarded_row_uses_the_rewarded_method(self):
        rewarded = [line for line in self.rows() if line.startswith("| Rewarded")][0]
        self.assertIn("showRewarded", rewarded)
        self.assertNotIn("showInterstitial", rewarded)

    def test_the_rewarded_call_site_is_wired_to_rewarded(self):
        skill = read(SKILL)
        self.assertIn("A rewarded trigger calls `showRewarded` and nothing else", skill)
        code = example("screen_usage.dart")
        unlock = code[code.index("unlockHint"):code.index("registerAppOpen")]
        self.assertIn("showRewarded", unlock)
        self.assertNotIn("showInterstitial", unlock)

    def test_the_interstitial_call_site_stays_interstitial(self):
        code = example("screen_usage.dart")
        block = code[code.index("afterExport"):code.index("unlockHint")]
        self.assertIn("showInterstitial", block)
        self.assertNotIn("showRewarded", block)


class InitializationTest(unittest.TestCase):
    def test_initialization_happens_once(self):
        skill = read(SKILL)
        self.assertIn("Initialization happens once", skill)
        self.assertIn("The consent helper never initializes", skill)

    def test_the_consent_snippet_never_initializes(self):
        body = read(REF_DIR / "consent.md")
        block = SNIPPET.search(body).group(1)
        self.assertNotIn("MobileAds.instance.initialize", block)
        self.assertIn("initializeAds", block)
        self.assertIn("called in exactly one place", body)

    def test_only_the_adapter_initializes_the_sdk(self):
        callers = [p.name for p in EXAMPLES.glob("*.dart")
                   if "MobileAds.instance.initialize" in read(p)]
        self.assertEqual(callers, ["admob_adapter.dart"])


class AppOpenTest(unittest.TestCase):
    def test_the_choice_is_offered_and_the_default_is_stated(self):
        skill = read(SKILL)
        self.assertIn("Cold start only, or also on resume", skill)
        self.assertIn("the default is cold start only", skill)
        self.assertIn("App open honours the mode he chose", skill)

    def test_the_code_honours_the_choice(self):
        code = example("admob_app_open.dart")
        self.assertIn("enum AppOpenMode { coldStartOnly, alsoOnResume }", code)
        self.assertIn("appOpenMode == AppOpenMode.alsoOnResume", code)
        self.assertIn("const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;", code)
        self.assertIn("isFirstLaunch", code)


if __name__ == "__main__":
    unittest.main()
