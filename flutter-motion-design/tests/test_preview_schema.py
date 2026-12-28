"""A wrong spec fails with a message that names the field."""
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
example_raw = fx.example_raw
minimal = fx.minimal
errors_from = fx.errors_from
EXAMPLE_SPEC = fx.EXAMPLE_SPEC
EXAMPLE_PAGE = fx.EXAMPLE_PAGE
TEMPLATE = fx.TEMPLATE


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
