"""The selector: fixtures, exclusions, errors, and a stable five-line plan."""
import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PICK = ROOT / "scripts" / "pick.py"
FIX = ROOT / "tests" / "fixtures"
FIXTURES = sorted(p.stem for p in FIX.glob("*.txt"))


def run(*args):
    return subprocess.run([sys.executable, str(PICK)] + [str(a) for a in args],
                          capture_output=True, text=True, cwd=str(ROOT))


class Plans(unittest.TestCase):
    def test_every_fixture_plans_what_it_planned_before(self):
        self.assertGreaterEqual(len(FIXTURES), 4)
        for name in FIXTURES:
            got = run(FIX / (name + ".txt"), "--json")
            self.assertEqual(got.returncode, 0, got.stderr)
            expected = json.loads((FIX / (name + ".expected.json")).read_text(encoding="utf-8"))
            self.assertEqual(expected, json.loads(got.stdout), "%s plan changed" % name)

    def test_print_output_is_five_lines(self):
        for name in FIXTURES:
            out = run(FIX / (name + ".txt")).stdout
            self.assertEqual(len(out.strip().splitlines()), 5, name)

    def test_plan_writes_to_a_file(self):
        target = FIX / "_tmp_plan.json"
        try:
            self.assertEqual(run(FIX / "tasks.txt", "--plan-json", target).returncode, 0)
            plan = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(plan["mode"], "medium")
            self.assertTrue(all(m["duration_ms"] >= 0 for m in plan["motions"]))
            self.assertTrue(all(m["target"] for m in plan["motions"]))
        finally:
            target.unlink(missing_ok=True)


class Rules(unittest.TestCase):
    def plan(self, name, *extra):
        got = run(FIX / (name + ".txt"), "--json", *extra)
        self.assertEqual(got.returncode, 0, got.stderr)
        return json.loads(got.stdout)

    def test_one_hero_at_most(self):
        for name in FIXTURES:
            heroes = [m["id"] for m in self.plan(name)["motions"] if m["tier"] == "hero"]
            self.assertLessEqual(len(heroes), 1, name)

    def test_hero_row_is_dropped_when_the_inventory_asks_for_another_hero(self):
        self.assertEqual(self.plan("tasks")["hero"], "none")
        onboarding = self.plan("onboarding")
        self.assertEqual(onboarding["hero"], "state.onboarding")
        reasons = {e["id"]: e["reason"] for e in onboarding["excluded"]}
        self.assertIn("splash.staged", reasons)
        self.assertIn("hero motion", reasons["splash.staged"])

    def test_alternatives_are_not_motions(self):
        tasks = self.plan("tasks")
        chosen = {m["id"] for m in tasks["motions"]}
        self.assertTrue(tasks["alternatives"], "a route push has alternative transitions")
        for alt in tasks["alternatives"]:
            self.assertNotIn(alt["id"], chosen)

    def test_over_budget_is_capped(self):
        everything = self.plan("everything")
        reasons = [e["reason"] for e in everything["excluded"]]
        self.assertTrue(any("12-motion budget" in r for r in reasons), reasons)
        self.assertLessEqual(everything["budget"]["controllers_max"], 12)

    def test_a_cost_c_row_is_allowed_once(self):
        desktop = self.plan("heavy")
        rows = {m["id"]: m for m in desktop["motions"]}
        self.assertIn("desktop.window-resize", rows)
        self.assertEqual(rows["desktop.window-resize"]["cost"], "C")

    def test_mode_override_changes_durations(self):
        calm = self.plan("tasks", "--mode", "calm")
        medium = self.plan("tasks")
        self.assertEqual(calm["mode"], "calm")
        self.assertNotEqual([m["duration_ms"] for m in calm["motions"]],
                            [m["duration_ms"] for m in medium["motions"]])


class Errors(unittest.TestCase):
    def test_unknown_element_is_refused_with_the_vocabulary(self):
        bad = FIX / "_tmp_bad.txt"
        try:
            bad.write_text("screen: x\nmode: medium\npull_refresh: refresh\n", encoding="utf-8")
            got = run(bad)
            self.assertEqual(got.returncode, 3)
            self.assertIn("unknown element", got.stderr)
            self.assertIn("scroll_view", got.stderr)
        finally:
            bad.unlink(missing_ok=True)

    def test_unknown_event_is_refused(self):
        bad = FIX / "_tmp_bad2.txt"
        try:
            bad.write_text("screen: x\nmode: medium\ndrawer: edge-swipe\n", encoding="utf-8")
            got = run(bad)
            self.assertEqual(got.returncode, 3)
            self.assertIn("unknown event", got.stderr)
        finally:
            bad.unlink(missing_ok=True)

    def test_bad_mode_is_refused(self):
        bad = FIX / "_tmp_bad3.txt"
        try:
            bad.write_text("screen: x\nmode: slow\nbutton: press\n", encoding="utf-8")
            self.assertEqual(run(bad).returncode, 2)
        finally:
            bad.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
