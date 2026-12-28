"""Flutter's curve and spring maths, and the page's copy of them."""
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

import preview_fixtures as fx

mp = fx.mp
EXAMPLE_SPEC = fx.EXAMPLE_SPEC
EXAMPLE_PAGE = fx.EXAMPLE_PAGE
TEMPLATE = fx.TEMPLATE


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
