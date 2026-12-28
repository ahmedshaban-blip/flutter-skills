"""The page may not state a timing the catalogue does not have."""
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


class CatalogueTest(unittest.TestCase):
    """The page may not state a timing the catalogue does not have."""

    def setUp(self):
        self.catalogue = mp.load_catalogue()

    def test_the_catalogue_is_found_and_parsed(self):
        self.assertGreater(len(self.catalogue), 100)
        for key in ("id", "element", "event", "target", "d", "curve", "cost", "reduced"):
            self.assertIn(key, self.catalogue["list.stagger"])

    def test_a_row_supplies_its_duration_for_the_mode(self):
        for mode, expected in (("calm", 250), ("medium", 600), ("bold", 1200)):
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
