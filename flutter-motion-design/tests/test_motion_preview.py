#!/usr/bin/env python3
"""Suite for motion_preview.py - stdlib unittest only.

Run from the skill root:
    python -m unittest discover -s test -p "test_*.py" -v

What it proves:
  * the solvers are the same maths Flutter runs (Cubic, SpringDescription)
  * the page is self-contained: no URL, no font, no image, no request of any kind
  * every proposal reaches the page with its numbers, and the numbers match the
    Dart snippet printed next to them
  * a wrong spec fails with a message that names the field
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import motion_preview as mp  # noqa: E402

EXAMPLE_SPEC = os.path.join(ROOT, "assets", "example-spec.json")
EXAMPLE_PAGE = os.path.join(ROOT, "assets", "example-preview.html")
TEMPLATE = os.path.join(ROOT, "assets", "preview-template.html")


# ---------------------------------------------------------------- fixtures

def example_raw():
    with open(EXAMPLE_SPEC, "r", encoding="utf-8") as fh:
        return json.load(fh)


def minimal():
    """The smallest spec that should render: one screen, one proposal."""
    return {
        "screen": {
            "name": "Detail",
            "tokens": {
                "colors": {
                    "surface": "#FFFFFF", "surfaceAlt": "#F4F4F4", "text": "#111111",
                    "muted": "#666666", "accent": "#0F5132", "onAccent": "#FFFFFF",
                    "border": "#DDDDDD",
                },
                "type": {
                    "family": "Inter",
                    "display": {"size": 30, "weight": 600},
                    "title": {"size": 18, "weight": 600},
                    "body": {"size": 15},
                    "label": {"size": 11, "weight": 600},
                },
                "radii": {"card": 20, "button": 14},
            },
            "blocks": [
                {"kind": "bar", "id": "bar", "title": "Detail"},
                {"kind": "row", "id": "row1", "title": "One", "value": "1"},
                {"kind": "button", "id": "cta", "label": "Continue"},
            ],
        },
        "proposals": [{
            "id": "rows",
            "name": "Rows arrive",
            "targets": ["row1"],
            "motion": {
                "duration": 450,
                "curve": "easeOutCubic",
                "from": {"opacity": 0, "y": 16},
                "to": {"opacity": 1, "y": 0},
            },
        }],
    }


def errors_from(spec):
    try:
        mp.normalize(spec)
    except mp.SpecError as exc:
        return exc.problems
    return []


def build_page(spec, template=None):
    return mp.render(mp.normalize(spec), template=template)


def attributes(page):
    return re.findall(r'\b(?:href|src|srcset|action|data-src)\s*=\s*"([^"]*)"', page)


# ---------------------------------------------------------------- curves

class CurveTest(unittest.TestCase):
    def test_endpoints_are_exact(self):
        for name, points in mp.NAMED_CURVES.items():
            self.assertEqual(mp.cubic_value(points, 0.0), 0.0, name)
            self.assertEqual(mp.cubic_value(points, 1.0), 1.0, name)

    def test_ease_out_cubic_is_ahead_of_linear_halfway(self):
        # easeOutCubic is a fast start with a soft landing, so at 50% of the
        # time it is well past 50% of the distance.
        value = mp.cubic_value(mp.NAMED_CURVES["easeOutCubic"], 0.5)
        self.assertGreater(value, 0.75)
        self.assertLess(value, 0.9)

    def test_linear_is_the_identity(self):
        for t in (0.1, 0.25, 0.5, 0.75, 0.93):
            self.assertAlmostEqual(mp.cubic_value(mp.NAMED_CURVES["linear"], t), t, places=6)

    def test_ease_out_back_overshoots_past_one(self):
        points = mp.NAMED_CURVES["easeOutBack"]
        peak = max(mp.cubic_value(points, i / 100.0) for i in range(101))
        self.assertGreater(peak, 1.0)

    def test_cubic_matches_the_css_definition_at_a_known_point(self):
        # cubic-bezier(0.25, 0.1, 0.25, 1) is the CSS "ease", and at half the
        # time it is already 80.24% of the way: the value every browser gives.
        self.assertAlmostEqual(mp.cubic_value((0.25, 0.1, 0.25, 1.0), 0.5), 0.8024, places=4)


class SpringTest(unittest.TestCase):
    spring = {"mass": 1.0, "stiffness": 240.0, "damping": 26.0}

    def test_starts_at_zero_and_lands_on_one(self):
        self.assertAlmostEqual(mp.spring_value(self.spring, 0.0), 0.0, places=9)
        self.assertAlmostEqual(mp.spring_value(self.spring, 3.0), 1.0, places=3)

    def test_overshoot_peaks_where_the_maths_says(self):
        # For an underdamped spring released from rest the first peak sits at
        # pi / w, with w = sqrt(4mk - c^2) / 2m. Not a fitted number: the
        # analytic answer, so the solver is checked against the physics.
        m, k, c = 1.0, 240.0, 26.0
        w = (4 * m * k - c * c) ** 0.5 / (2 * m)
        peak_ms = int(round(1000 * 3.141592653589793 / w))
        profile = mp.spring_profile(self.spring)
        self.assertLessEqual(abs(profile["peakMs"] - peak_ms), 2)
        self.assertGreater(profile["overshootPct"], 0.5)
        self.assertLess(profile["overshootPct"], 1.5)

    def test_a_soft_spring_overshoots_less_than_a_stiff_one(self):
        soft = mp.spring_profile({"mass": 1.0, "stiffness": 180.0, "damping": 30.0})
        stiff = mp.spring_profile({"mass": 1.0, "stiffness": 300.0, "damping": 20.0})
        self.assertLess(soft["overshootPct"], stiff["overshootPct"])

    def test_overdamped_spring_never_crosses_one(self):
        profile = mp.spring_profile({"mass": 1.0, "stiffness": 100.0, "damping": 40.0})
        self.assertEqual(profile["overshootPct"], 0.0)

    def test_critically_damped_spring_settles_without_overshoot(self):
        # damping = 2*sqrt(m*k) is the boundary; the solver must not divide by zero.
        profile = mp.spring_profile({"mass": 1.0, "stiffness": 100.0, "damping": 20.0})
        self.assertEqual(profile["overshootPct"], 0.0)
        self.assertGreater(profile["settleMs"], 0)
        self.assertLess(profile["settleMs"], 2000)


# ---------------------------------------------------------------- schema

class SchemaTest(unittest.TestCase):
    def test_the_example_spec_is_valid(self):
        spec = mp.normalize(example_raw())
        self.assertEqual(len(spec["proposals"]), 6)
        self.assertEqual(spec["screen"]["frame"], {"width": 412, "height": 915})

    def test_a_missing_colour_names_the_field_and_says_where_it_comes_from(self):
        raw = minimal()
        del raw["screen"]["tokens"]["colors"]["accent"]
        problems = errors_from(raw)
        self.assertTrue(problems)
        self.assertIn("screen.tokens.colors.accent", problems[0])
        self.assertIn("theme", problems[0])

    def test_tokens_are_required_because_the_preview_has_no_default_palette(self):
        raw = minimal()
        del raw["screen"]["tokens"]
        problems = errors_from(raw)
        self.assertIn("screen.tokens", problems[0])

    def test_an_unknown_curve_lists_the_ones_that_work(self):
        raw = minimal()
        raw["proposals"][0]["motion"]["curve"] = "easeOutCubicish"
        problems = errors_from(raw)
        self.assertTrue(any("unknown curve" in p for p in problems))
        self.assertTrue(any("easeOutCubic" in p for p in problems))

    def test_a_curve_can_be_four_points(self):
        raw = minimal()
        raw["proposals"][0]["motion"]["curve"] = {"kind": "cubic", "points": [0.2, 0.0, 0.0, 1.0]}
        spec = mp.normalize(raw)
        curve = spec["proposals"][0]["motion"]["curve"]
        self.assertEqual(curve["kind"], "cubic")
        self.assertEqual(curve["points"], [0.2, 0.0, 0.0, 1.0])

    def test_curve_points_outside_the_x_range_are_refused(self):
        raw = minimal()
        raw["proposals"][0]["motion"]["curve"] = {"kind": "cubic", "points": [1.4, 0, 0, 1]}
        problems = errors_from(raw)
        self.assertTrue(any("between 0 and 1" in p for p in problems))

    def test_a_typo_gets_a_suggestion(self):
        raw = minimal()
        raw["proposals"][0]["motion"]["staggard"] = 35
        problems = errors_from(raw)
        self.assertTrue(any("did you mean 'stagger'" in p for p in problems), problems)

    def test_a_target_that_is_not_a_block_is_refused(self):
        raw = minimal()
        raw["proposals"][0]["targets"] = ["row9"]
        problems = errors_from(raw)
        self.assertTrue(any("row9" in p and "known ids" in p for p in problems), problems)

    def test_the_whole_screen_can_be_the_target(self):
        raw = minimal()
        raw["proposals"][0]["targets"] = ["screen"]
        self.assertEqual(mp.normalize(raw)["proposals"][0]["targets"], ["screen"])

    def test_duplicate_proposal_ids_are_refused(self):
        raw = minimal()
        second = json.loads(json.dumps(raw["proposals"][0]))
        raw["proposals"].append(second)
        problems = errors_from(raw)
        self.assertTrue(any("duplicate proposal id" in p for p in problems))

    def test_no_proposals_is_an_error_not_an_empty_page(self):
        raw = minimal()
        raw["proposals"] = []
        problems = errors_from(raw)
        self.assertTrue(any(p.startswith("proposals:") for p in problems))

    def test_a_missing_duration_is_named(self):
        raw = minimal()
        del raw["proposals"][0]["motion"]["duration"]
        problems = errors_from(raw)
        self.assertTrue(any("duration" in p for p in problems))

    def test_broken_json_reports_where(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "spec.json")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('{"screen": ,}')
            with self.assertRaises(mp.SpecError) as caught:
                mp.load_spec(path)
            self.assertIn("line 1", str(caught.exception))

    def test_every_problem_is_reported_at_once(self):
        raw = minimal()
        del raw["screen"]["tokens"]["colors"]["accent"]
        del raw["screen"]["tokens"]["colors"]["border"]
        raw["proposals"][0]["targets"] = ["nope"]
        problems = errors_from(raw)
        self.assertGreaterEqual(len(problems), 3)

    def test_a_spring_needs_no_duration_and_gets_its_settle_time(self):
        raw = minimal()
        motion = raw["proposals"][0]["motion"]
        motion.pop("duration")
        motion["curve"] = {"kind": "spring", "mass": 1, "stiffness": 240, "damping": 26}
        spec = mp.normalize(raw)
        profile = spec["proposals"][0]["motion"]["curve"]["profile"]
        self.assertEqual(spec["proposals"][0]["motion"]["duration"], profile["settleMs"])

    def test_a_spring_cut_short_warns_instead_of_lying(self):
        raw = minimal()
        motion = raw["proposals"][0]["motion"]
        motion["duration"] = 200
        motion["curve"] = {"kind": "spring", "mass": 1, "stiffness": 240, "damping": 26}
        spec = mp.normalize(raw)
        warnings = spec["proposals"][0]["motion"]["warnings"]
        self.assertTrue(warnings)
        self.assertIn("cut off", warnings[0])
        self.assertIn("200", warnings[0])


# ---------------------------------------------------------------- the page

class PageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = mp.normalize(example_raw())
        cls.page = mp.render(cls.spec)

    def test_nothing_is_left_unsubstituted(self):
        self.assertNotIn("@@", self.page)

    def test_no_url_anywhere(self):
        self.assertNotIn("http", self.page.lower())
        self.assertNotIn("//cdn", self.page)

    def test_every_attribute_is_inline_data_or_absent(self):
        for value in attributes(self.page):
            self.assertTrue(value.startswith("data:") or value == "",
                            "attribute points outside the file: %r" % value)

    def test_no_network_apis_or_external_loads(self):
        for forbidden in ("<script src", "<img", "<iframe", "@font-face", "@import",
                          "fetch(", "XMLHttpRequest", "integrity=", "crossorigin",
                          "url(http", "srcset=", "importScripts"):
            self.assertNotIn(forbidden, self.page, forbidden)

    def test_no_css_url_points_off_the_page(self):
        for url in re.findall(r"url\(([^)]*)\)", self.page):
            self.assertTrue(url.strip().strip("'\"").startswith("data:"), url)

    def test_every_proposal_is_on_the_page_with_its_numbers(self):
        for prop in self.spec["proposals"]:
            self.assertIn(prop["name"], self.page)
            self.assertIn('data-proposal="%s"' % prop["id"], self.page)
            rows = dict(mp.motion_numbers(prop))
            self.assertIn("<dt>Duration</dt>", self.page)
            self.assertIn(rows["Duration"], self.page)
            if prop["motion"]["curve"]["kind"] == "cubic":
                self.assertIn(prop["motion"]["curve"]["name"], self.page)

    def test_the_numbers_are_the_dart_numbers(self):
        for prop in self.spec["proposals"]:
            snippet = mp.dart_snippet(prop)
            motion = prop["motion"]
            curve = motion["curve"]
            if curve["kind"] == "spring":
                spring = curve["spring"]
                self.assertIn("stiffness: %g" % spring["stiffness"], snippet)
                self.assertIn("damping: %g" % spring["damping"], snippet)
                self.assertIn("SpringSimulation", snippet)
                self.assertIn("%d ms" % curve["profile"]["settleMs"],
                              dict(mp.motion_numbers(prop))["Duration"].replace("<b>", "")
                              .replace("</b>", ""))
            else:
                self.assertIn("milliseconds: %d" % motion["duration"], snippet)
                if curve["name"] in mp.NAMED_CURVES:
                    self.assertIn("Curves.%s" % curve["name"], snippet)
                self.assertIn("Cubic(%s)" % ", ".join("%g" % p for p in curve["points"]), snippet)

    def test_the_frame_is_the_size_the_spec_asked_for(self):
        self.assertIn("width:412px", self.page)
        self.assertIn("height:915px", self.page)

    def test_the_project_tokens_reach_the_frame(self):
        colors = self.spec["screen"]["tokens"]["colors"]
        for key in ("surface", "accent", "text"):
            self.assertIn(colors[key], self.page)
        self.assertIn("--r-card:20px", self.page)

    def test_every_control_the_brief_asks_for_is_there(self):
        self.assertIn('data-act="replay"', self.page)
        self.assertIn('data-speed="1"', self.page)
        self.assertIn('data-speed="0.5"', self.page)
        self.assertIn('data-speed="0.25"', self.page)
        self.assertIn('data-act="reduced"', self.page)
        self.assertIn("Reduced motion", self.page)

    def test_the_animated_elements_are_addressable(self):
        for prop in self.spec["proposals"]:
            for target in prop["targets"]:
                self.assertIn('data-mid="%s"' % target, self.page)

    def test_building_twice_gives_the_same_bytes(self):
        self.assertEqual(self.page, mp.render(mp.normalize(example_raw())))

    def test_a_minimal_spec_renders(self):
        page = build_page(minimal())
        self.assertIn("Rows arrive", page)
        self.assertIn('data-mid="row1"', page)


class CatalogueTest(unittest.TestCase):
    """The page may not state a timing the catalogue does not have."""

    def setUp(self):
        self.catalogue = mp.load_catalogue()

    def test_the_catalogue_is_found_and_parsed(self):
        self.assertGreater(len(self.catalogue), 100)
        for key in ("id", "element", "event", "target", "d", "curve", "cost", "reduced"):
            self.assertIn(key, self.catalogue["list.stagger"])

    def test_a_row_supplies_its_duration_for_the_mode(self):
        for mode, expected in (("calm", 250), ("medium", 600), ("bold", 950)):
            raw = minimal()
            raw["screen"]["mode"] = mode
            raw["proposals"][0]["row"] = "overlay.dialog"
            raw["proposals"][0]["motion"].pop("curve")
            raw["proposals"][0]["motion"].pop("duration", None)
            spec = mp.normalize(raw, catalogue=self.catalogue)
            motion = spec["proposals"][0]["motion"]
            self.assertEqual(motion["row"], "overlay.dialog")
            self.assertEqual(motion["duration"], expected, mode)

    def test_a_row_the_mode_does_not_use_is_refused_with_a_reason(self):
        raw = minimal()
        raw["screen"]["mode"] = "calm"
        raw["proposals"][0]["row"] = "nav.hero"
        raw["proposals"][0]["motion"].pop("curve")
        problems = errors_from(raw)
        self.assertTrue(any("not used in calm mode" in p for p in problems), problems)

    def test_an_unknown_row_points_at_the_selector(self):
        raw = minimal()
        raw["proposals"][0]["row"] = "list.staggerr"
        problems = errors_from(raw)
        self.assertTrue(any("not a row in references/catalogue.md" in p for p in problems), problems)
        self.assertTrue(any("pick.py" in p for p in problems), problems)

    def test_a_spring_row_keeps_the_catalogue_constructor(self):
        raw = minimal()
        raw["proposals"][0]["row"] = "list.reorder"
        raw["proposals"][0]["motion"].pop("curve")
        raw["proposals"][0]["motion"].pop("duration", None)
        spec = mp.normalize(raw, catalogue=self.catalogue)
        curve = spec["proposals"][0]["motion"]["curve"]
        self.assertEqual(curve["kind"], "spring")
        self.assertIn("withDurationAndBounce", curve["dart"])
        snippet = mp.dart_snippet(spec["proposals"][0])
        self.assertIn("withDurationAndBounce", snippet)
        self.assertIn("SpringSimulation", snippet)

    def test_a_spring_row_maps_bounce_to_a_damping_ratio(self):
        soft = mp.spring_from_duration_bounce(400, 0.2)
        stiff = mp.spring_from_duration_bounce(400, 0.5)
        self.assertGreater(stiff["damping"] / (2 * (stiff["stiffness"] ** 0.5)), 0.0)
        profile = mp.spring_profile(soft)
        self.assertGreater(profile["overshootPct"], 5.0)
        self.assertLess(profile["overshootPct"], 40.0)

    def test_a_haptic_row_says_on_the_card_that_it_cannot_be_drawn(self):
        raw = minimal()
        raw["proposals"][0]["row"] = "like.save"
        raw["proposals"][0]["motion"].pop("curve")
        raw["proposals"][0]["motion"].pop("duration", None)
        spec = mp.normalize(raw, catalogue=self.catalogue)
        note = spec["proposals"][0]["motion"]["side_note"]
        self.assertIn("haptic", note)
        self.assertIn("cannot be drawn", note)
        page = mp.render(spec)
        self.assertIn("cannot be drawn", page)

    def test_a_cost_c_row_is_flagged(self):
        note = mp.row_side_note({"target": "something moves", "cost": "C"})
        self.assertIn("device profile", note)

    def test_the_example_names_only_real_rows(self):
        for prop in mp.normalize(example_raw())["proposals"]:
            self.assertIn(prop["motion"]["row"], self.catalogue)
            self.assertIn('class="tag">%s<' % prop["motion"]["row"],
                          mp.render(mp.normalize(example_raw())))


class CommittedDemoTest(unittest.TestCase):
    def test_the_committed_page_is_what_the_script_writes(self):
        # The demo in assets/ is generated, never hand-edited: if this fails,
        # run `python3 scripts/motion_preview.py build assets/example-spec.json
        # -o assets/example-preview.html`.
        with open(EXAMPLE_PAGE, "r", encoding="utf-8") as fh:
            committed = fh.read()
        fresh = mp.render(mp.normalize(example_raw()))
        self.assertEqual(committed, fresh,
                         "assets/example-preview.html is out of date with its spec")

    def test_the_committed_page_is_self_contained_too(self):
        with open(EXAMPLE_PAGE, "r", encoding="utf-8") as fh:
            page = fh.read()
        self.assertNotIn("http", page.lower())
        for value in attributes(page):
            self.assertTrue(value.startswith("data:") or value == "")


# ---------------------------------------------------------------- solvers agree

class SolverParityTest(unittest.TestCase):
    """The page's JavaScript solvers and this script's solvers must agree.

    The page animates with its own copy of the maths (it has to: one file, no
    imports), so the copy is extracted from the built page and run under node.
    """

    def setUp(self):
        if not shutil.which("node"):
            self.skipTest("node is not on PATH")

    def _block(self):
        with open(EXAMPLE_PAGE, "r", encoding="utf-8") as fh:
            page = fh.read()
        match = re.search(r"// -- solvers.*?\n(.*?)\n  // -- end solvers --", page, re.S)
        self.assertIsNotNone(match, "the solver block markers are gone from the template")
        return match.group(1)

    def test_js_and_python_agree_on_curves_and_springs(self):
        harness = self._block() + """
const out = {cubic: [], spring: []};
const curves = [[0.215,0.61,0.355,1.0],[0.55,0.055,0.675,0.19],[0.175,0.885,0.32,1.275]];
const ts = [0,0.05,0.1,0.25,0.4,0.5,0.6,0.75,0.9,0.99,1];
for (const c of curves) { const f = cubic(c); for (const t of ts) out.cubic.push([c, t, f(t)]); }
const springs = [[1,240,26],[1,180,30],[1,300,20]];
for (const s of springs) { const f = spring({mass:s[0],stiffness:s[1],damping:s[2]});
  for (let t = 0; t <= 1.2; t += 0.05) out.spring.push([s, +t.toFixed(2), f(t)]); }
console.log(JSON.stringify(out));
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "solvers.js")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(harness)
            result = subprocess.run([shutil.which("node"), path],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    universal_newlines=True)
        self.assertEqual(result.returncode, 0, result.stderr[:500])
        data = json.loads(result.stdout)
        for points, t, value in data["cubic"]:
            self.assertAlmostEqual(mp.cubic_value(tuple(points), t), value, places=5)
        for spring, t, value in data["spring"]:
            self.assertAlmostEqual(
                mp.spring_value({"mass": spring[0], "stiffness": spring[1],
                                 "damping": spring[2]}, t), value, places=9)


# ---------------------------------------------------------------- cli

class CommandLineTest(unittest.TestCase):
    def test_build_writes_a_page_and_says_where(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "nested", "preview.html")
            stdout = StringIO()
            with redirect_stdout(stdout):
                mp.main(["build", EXAMPLE_SPEC, "-o", out])
            self.assertTrue(os.path.isfile(out))
            self.assertIn("open it:", stdout.getvalue())

    def test_a_bad_spec_exits_2_and_names_the_field_on_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = minimal()
            raw["screen"]["tokens"]["colors"]["surface"] = "white"
            path = os.path.join(tmp, "spec.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(raw, fh)
            stderr = StringIO()
            with redirect_stderr(stderr):
                code = mp.main(["build", path, "-o", os.path.join(tmp, "x.html")])
            self.assertEqual(code, mp.EXIT_BAD_SPEC)
            self.assertIn("screen.tokens.colors.surface", stderr.getvalue())
            self.assertIn("#1A1A1A", stderr.getvalue())
            self.assertFalse(os.path.exists(os.path.join(tmp, "x.html")))

    def test_check_prints_the_numbers_without_writing_anything(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                stdout = StringIO()
                with redirect_stdout(stdout):
                    code = mp.main(["check", EXAMPLE_SPEC])
                self.assertEqual(code, 0)
                self.assertEqual(os.listdir(tmp), [])
            finally:
                os.chdir(cwd)
        text = stdout.getvalue()
        self.assertIn("600 ms", text)
        self.assertIn("outCubic", text)
        self.assertIn("35 ms", text)
        self.assertIn("list.stagger", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
