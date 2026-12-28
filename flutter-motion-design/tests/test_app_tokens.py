"""The demo app's numbers are the skill's numbers.

`motion-demo-app` keeps the mode table in one Dart file and the catalogue rows it
animates in another. This test fails the moment either drifts from
`references/policy.md` or `references/catalogue.md`, fails if a widget starts
carrying a duration of its own, and fails if a hand-written app file grows past
the 150-line rule.
"""
import importlib.util
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pick", ROOT / "scripts" / "pick.py")
pick = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pick)

APP = ROOT.parent / "motion-demo-app"
MODE_TOKENS = APP / "lib" / "src" / "motion" / "mode_tokens.dart"
MOTION_ROWS = APP / "lib" / "src" / "motion" / "motion_rows.dart"
REDUCED_GATE = APP / "lib" / "src" / "motion" / "reduced_gate.dart"
MOTION_DIR = APP / "lib" / "src" / "motion"

MODES = ("calm", "medium", "bold")
POLICY = (ROOT / "references" / "policy.md").read_text(encoding="utf-8")
CATALOGUE = (ROOT / "references" / "catalogue.md").read_text(encoding="utf-8")

MODE_RE = re.compile(
    r"'(?P<mode>calm|medium|bold)': ModeTokens\(name: '(?P<name>\w+)', "
    r"enterMs: (?P<enter>\d+), exitMs: (?P<exit>\d+), moveMs: (?P<move>\d+), "
    r"travel: (?P<travel>\d+), scaleFrom: (?P<scale>[\d.]+), staggerMs: (?P<stagger>\d+), "
    r"maxStaggered: (?P<max>\d+), hero: (?P<hero>true|false)\)"
)
ROW_RE = re.compile(
    r"MotionRowTokens\(id: '(?P<id>[\w.\-]+)', calmMs: (?P<calm>\d+), "
    r"mediumMs: (?P<medium>\d+), boldMs: (?P<bold>\d+), curve: '(?P<curve>\w+)', "
    r"reduced: '(?P<reduced>\w+)'\)"
)
CURVE_RE = re.compile(r"'(\w+)': Curves\.\w+")


def policy_modes():
    """The skill's mode table, as written in references/policy.md."""
    rows = pick.table(POLICY, "## Modes", "## Nine principles", 13)
    return {row[0]: row for row in rows}


def catalogue_rows():
    """The catalogue rows by id."""
    rows = pick.table(CATALOGUE, "## Rows", "## Implicit widget index", 11)
    return {dict(zip(pick.KEYS, cells))["id"]: dict(zip(pick.KEYS, cells)) for cells in rows}


@unittest.skipUnless(APP.is_dir(), "the demo app is not in this checkout")
class AppTokens(unittest.TestCase):
    def test_the_mode_table_matches_the_skill_s_table(self):
        table = policy_modes()
        found = {m.group("mode"): m.groupdict() for m in MODE_RE.finditer(MODE_TOKENS.read_text(encoding="utf-8"))}
        self.assertEqual(sorted(found), sorted(MODES), "mode_tokens.dart lost a mode")
        for mode in MODES:
            row = table[mode]
            tokens = found[mode]
            self.assertEqual(tokens["name"], mode)
            self.assertEqual(int(tokens["enter"]), int(row[2]), "%s enter" % mode)
            self.assertEqual(int(tokens["exit"]), int(row[3]), "%s exit" % mode)
            self.assertEqual(int(tokens["move"]), int(row[4]), "%s move" % mode)
            self.assertEqual(int(tokens["travel"]), int(row[5]), "%s travel" % mode)
            self.assertEqual(float(tokens["scale"]), float(row[6]), "%s scale from" % mode)
            self.assertEqual(int(tokens["stagger"]), int(row[7]), "%s stagger" % mode)
            self.assertEqual(int(tokens["max"]), int(row[8]), "%s max staggered" % mode)
            self.assertEqual(tokens["hero"] == "true", row[12].strip() == "yes", "%s hero" % mode)

    def test_every_row_the_app_animates_is_the_catalogue_row(self):
        rows = catalogue_rows()
        found = [m.groupdict() for m in ROW_RE.finditer(MOTION_ROWS.read_text(encoding="utf-8"))]
        self.assertGreaterEqual(len(found), 8, "the app lost rows")
        for row in found:
            self.assertIn(row["id"], rows, "%s is not a catalogue row" % row["id"])
            source = rows[row["id"]]
            self.assertEqual(
                "%s/%s/%s" % (row["calm"], row["medium"], row["bold"]),
                source["d"],
                "%s durations" % row["id"],
            )
            self.assertEqual(row["curve"], source["curve"], "%s curve" % row["id"])
            self.assertEqual(row["reduced"], source["reduced"], "%s reduced" % row["id"])

    def test_the_reduced_fade_is_the_skill_s_fade(self):
        match = re.search(r"'fade' => reduced\(c\) \? const Duration\(milliseconds: (\d+)\)", POLICY)
        self.assertIsNotNone(match, "the skill's gate snippet changed shape")
        app = re.search(r"const int reducedFadeMs = (\d+);", REDUCED_GATE.read_text(encoding="utf-8"))
        self.assertIsNotNone(app, "reduced_gate.dart lost reducedFadeMs")
        self.assertEqual(app.group(1), match.group(1))

    def test_every_curve_the_rows_use_has_a_mapping(self):
        names = {m.group("curve") for m in ROW_RE.finditer(MOTION_ROWS.read_text(encoding="utf-8"))}
        mapped = set(CURVE_RE.findall((MOTION_DIR / "motion_curves.dart").read_text(encoding="utf-8")))
        self.assertEqual(sorted(names - mapped), [], "a row names a curve the app cannot draw")

    def test_no_widget_carries_a_duration_of_its_own(self):
        offenders = []
        for path in sorted(APP.rglob("*.dart")):
            if MOTION_DIR in path.parents or path.parent == APP / "test":
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"milliseconds:\s*\d", text) or re.search(r"\b\d+\s*ms\b", text):
                offenders.append(path.relative_to(APP).as_posix())
        self.assertEqual(offenders, [], "these files hold a duration outside the token file")

    def test_every_relative_import_resolves(self):
        broken = []
        for path in sorted(APP.rglob("*.dart")):
            text = path.read_text(encoding="utf-8")
            for target in re.findall(r"import '([^']+)'", text):
                if target.startswith(("package:", "dart:")):
                    continue
                if not (path.parent / target).resolve().exists():
                    broken.append("%s -> %s" % (path.relative_to(APP).as_posix(), target))
        self.assertEqual(broken, [], "these imports point at nothing")

    def test_no_hand_written_app_file_is_over_150_lines(self):
        for path in sorted(APP.rglob("*.dart")):
            lines = len(path.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(lines, 150, "%s is %d lines" % (path.name, lines))


if __name__ == "__main__":
    unittest.main()
