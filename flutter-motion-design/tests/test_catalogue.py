"""Catalogue integrity. A catalogue edit that breaks a rule fails here."""
import importlib.util
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pick", ROOT / "scripts" / "pick.py")
pick = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pick)

CAT = (ROOT / "references" / "catalogue.md").read_text(encoding="utf-8")
PKG = (ROOT / "references" / "packages.md").read_text(encoding="utf-8")
POLICY = (ROOT / "references" / "policy.md").read_text(encoding="utf-8")
ROWS = [dict(zip(pick.KEYS, c)) for c in pick.table(CAT, "## Rows", "## Implicit widget index", 11)]
ELEMENTS, EVENTS = pick.vocab(CAT)
PACKAGES = {c[0] for c in pick.table(PKG, "## Packages", "## Notes", 7)}
MODES = ("calm", "medium", "bold")
BY_ID = {r["id"]: r for r in ROWS}


def durations(row):
    parts = row["d"].split("/")
    assert len(parts) == 3, row["id"]
    return dict(zip(MODES, parts))


class Rows(unittest.TestCase):
    def test_every_row_has_eleven_fields(self):
        self.assertGreater(len(ROWS), 100)
        for r in ROWS:
            for key in pick.KEYS:
                self.assertTrue(r[key], "%s has an empty %s" % (r["id"], key))

    def test_ids_are_unique_and_dotted(self):
        ids = [r["id"] for r in ROWS]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")

    def test_vocabulary_is_respected(self):
        for r in ROWS:
            for el in [x.strip() for x in r["element"].split(",")]:
                self.assertIn(el, ELEMENTS, "%s names an element outside the vocabulary" % r["id"])
            for ev in [x.strip() for x in r["event"].split(",")]:
                self.assertIn(ev, EVENTS, "%s names an event outside the vocabulary" % r["id"])

    def test_every_element_and_event_is_covered(self):
        used_el = {e.strip() for r in ROWS for e in r["element"].split(",")}
        used_ev = {e.strip() for r in ROWS for e in r["event"].split(",")}
        self.assertEqual([], sorted(set(ELEMENTS) - used_el), "vocabulary elements with no row")
        self.assertEqual([], sorted(set(EVENTS) - used_ev), "vocabulary events with no row")

    def test_durations_costs_tiers_and_reduced_are_valid(self):
        for r in ROWS:
            for mode, d in durations(r).items():
                self.assertTrue(d == "-" or d.isdigit(), "%s bad duration %r" % (r["id"], d))
            self.assertIn(r["cost"], "ABC", r["id"])
            self.assertIn(r["tier"], ("core", "hero"), r["id"])
            self.assertIn(r["reduced"], ("instant", "fade", "none"), r["id"])
            self.assertNotIn("|", r["not_for"])

    def test_every_package_is_real_in_this_skill(self):
        for r in ROWS:
            if r["pkg"] != "core":
                self.assertIn(r["pkg"], PACKAGES, "%s names unknown package %s" % (r["id"], r["pkg"]))

    def test_hero_rows_are_rare(self):
        heroes = [r["id"] for r in ROWS if r["tier"] == "hero"]
        self.assertLessEqual(len(heroes), 5, heroes)


class Manifest(unittest.TestCase):
    def test_every_row_appears_in_the_manifest(self):
        manifest = pick.table(CAT, "## Coverage manifest", "## Out of scope", 2)
        named = {i.strip() for _, ids in manifest for i in ids.split(",")}
        self.assertEqual([], sorted(set(BY_ID) - named), "rows missing from the coverage manifest")

    def test_every_manifest_entry_is_a_real_row(self):
        manifest = pick.table(CAT, "## Coverage manifest", "## Out of scope", 2)
        unknown = [i.strip() for _, ids in manifest for i in ids.split(",") if i.strip() not in BY_ID]
        self.assertEqual([], unknown, "manifest names ids that are not rows")
        self.assertTrue(all(surface.strip() for surface, _ in manifest))


class Numbers(unittest.TestCase):
    def test_mode_table_agrees_with_the_catalogue(self):
        modes = pick.table(POLICY, "## Modes", "## Nine principles", 13)
        table = {row[0]: row for row in modes}
        self.assertEqual(sorted(table), sorted(MODES))
        for i, mode in enumerate(MODES):
            enter, exit_ = table[mode][2], table[mode][3]
            self.assertEqual(enter, durations(BY_ID["nav.push"])[mode], "enter disagrees with nav.push")
            self.assertEqual(exit_, durations(BY_ID["nav.pop"])[mode], "exit disagrees with nav.pop")

    def test_no_entry_point_restates_a_mode_number(self):
        banned = set()
        for row in pick.table(POLICY, "## Modes", "## Nine principles", 13):
            banned |= {row[2], row[3], row[4], row[6], row[7], row[8]}
        banned.discard("")
        allowed = {"16", "8"}  # frame budgets, not motion timings
        for name in ("SKILL.md", "README.md", "references/performance.md", "references/accessibility.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for value in re.findall(r"\b(\d+)\s?ms\b", text):
                self.assertNotIn(value, banned, "%s restates the mode number %s ms" % (name, value))
                self.assertTrue(value in allowed or value.isdigit(), name)
            for value in banned:
                self.assertNotRegex(text, r"\b%s\s?ms\b" % value, "%s restates %s ms" % (name, value))


class Packages(unittest.TestCase):
    def test_package_table_is_well_formed(self):
        rows = pick.table(PKG, "## Packages", "## Notes", 7)
        self.assertGreaterEqual(len(rows), 10)
        names = [r[0] for r in rows]
        self.assertEqual(len(names), len(set(names)))
        for pkg, version, published, adds, cost, platforms, verdict in rows:
            self.assertRegex(version, r"^\d+\.\d+\.\d+([-+][\w.]+)?$", pkg)
            self.assertRegex(published, r"^~?\d{4}-\d{2}-\d{2}$", pkg)
            self.assertIn(cost, "ABC", pkg)
            self.assertTrue(adds and platforms and verdict, pkg)

    def test_dropped_packages_are_not_referenced(self):
        for pkg in ("sliding_up_panel", "flutter_staggered_animations", "path_drawing", "motion"):
            self.assertNotIn(pkg, {r["pkg"] for r in ROWS}, "%s is dropped but still used" % pkg)


class Examples(unittest.TestCase):
    def test_every_example_is_named_after_a_row(self):
        names = {p.stem for p in (ROOT / "examples").glob("*.dart")}
        self.assertIn("motion_spec", names)
        unknown = sorted(names - set(BY_ID) - {"motion_spec"})
        self.assertEqual([], unknown, "examples named after no row")

    def test_relative_imports_resolve(self):
        for path in (ROOT / "examples").glob("*.dart"):
            for target in re.findall(r"import '(?!package:)([^']+)'", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / target).exists(), "%s imports missing %s" % (path.name, target))

    def test_examples_import_the_current_design_library(self):
        for path in (ROOT / "examples").glob("*.dart"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("package:flutter/material.dart", text, path.name)


class SizeRule(unittest.TestCase):
    def test_no_hand_written_file_over_150_lines(self):
        for path in list((ROOT / "examples").glob("*.dart")) + list((ROOT / "scripts").glob("*.py")) + list((ROOT / "tests").glob("*.py")):
            lines = len(path.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(lines, 150, "%s is %d lines" % (path.name, lines))


if __name__ == "__main__":
    unittest.main()
