"""The page: self-contained, every proposal with its numbers, the demo in sync."""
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
build_page = fx.build_page
attributes = fx.attributes
EXAMPLE_SPEC = fx.EXAMPLE_SPEC
EXAMPLE_PAGE = fx.EXAMPLE_PAGE
TEMPLATE = fx.TEMPLATE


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
