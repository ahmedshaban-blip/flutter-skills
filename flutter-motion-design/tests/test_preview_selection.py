"""Choosing: a checkbox per card and per group, a pace per card, and the list you copy back."""
import json
import os
import re
import unittest

import preview_fixtures as fx

mp = fx.mp
example_raw = fx.example_raw
build_page = fx.build_page
EXAMPLE_SPEC = fx.EXAMPLE_SPEC
EXAMPLE_PAGE = fx.EXAMPLE_PAGE
CATALOGUE = os.path.join(fx.ROOT, "references", "catalogue.md")


def row_durations(row_id):
    """The calm/medium/bold durations the catalogue file itself gives a row."""
    with open(CATALOGUE, "r", encoding="utf-8") as fh:
        for line in fh:
            cells = [c.strip() for c in line.split("|")]
            if len(cells) > 5 and cells[1] == row_id:
                return [int(x) for x in cells[5].split("/")]
    raise AssertionError("row %r is not in the catalogue" % row_id)


def card_block(page, proposal_id):
    start = page.index('data-proposal="%s"' % proposal_id)
    end = page.index("</article>", start)
    return page[start:end]


class SelectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = example_raw()
        cls.spec = mp.normalize(cls.raw)
        cls.page = mp.render(cls.spec)

    def test_every_proposal_names_the_area_it_belongs_to(self):
        for prop in self.spec["proposals"]:
            self.assertTrue(prop["group"])
            self.assertIsInstance(prop["order"], int)

    def test_the_page_groups_the_cards_by_area(self):
        groups = mp.group_cards(self.spec)
        self.assertGreater(len(groups), 1, "the example should show more than one area")
        for group in groups:
            self.assertIn('data-group="%s"' % group["name"], self.page)
            self.assertIn('<span class="count" data-group-count><b>0</b> / %d chosen'
                          % len(group["props"]), self.page)

    def test_every_card_has_a_checkbox_and_a_pace_of_its_own(self):
        self.assertEqual(self.page.count('type="checkbox" data-card-check'),
                         len(self.spec["proposals"]))
        for prop in self.spec["proposals"]:
            block = card_block(self.page, prop["id"])
            self.assertIn('type="checkbox"', block)
            for mode in ("calm", "medium", "bold"):
                pressed = "true" if mode == prop["mode"] else "false"
                self.assertIn('data-mode="%s" aria-pressed="%s"' % (mode, pressed), block)

    def test_every_mode_comes_from_this_cards_own_catalogue_row(self):
        for prop in self.spec["proposals"]:
            row = prop["motion"]["row"]
            self.assertTrue(row, "a proposal without a row has no numbers to show")
            expected = row_durations(row)
            payloads = mp.mode_payloads(prop)
            for mode, ms in zip(("calm", "medium", "bold"), expected):
                payload = payloads[mode]
                if ms == 0:
                    self.assertTrue(payload.get("unavailable"),
                                    "%s/%s should be unavailable" % (row, mode))
                    continue
                self.assertEqual(payload["duration"], ms, "%s in %s" % (row, mode))
                numbers = dict((label, value) for label, value in payload["numbers"])
                self.assertIn("%d ms" % ms, numbers["Duration"])
                self.assertIn(str(ms), payload["dart"])

    def test_a_card_prints_the_numbers_of_its_own_mode(self):
        raw = example_raw()
        raw["proposals"][0]["mode"] = "bold"
        raw["proposals"][1]["mode"] = "medium"
        page = mp.render(mp.normalize(raw))
        bold = card_block(page, raw["proposals"][0]["id"])
        medium = card_block(page, raw["proposals"][1]["id"])
        self.assertIn("%d ms" % row_durations("nav.push")[2], bold)
        self.assertIn("%d ms" % row_durations("list.stagger")[1], medium)
        self.assertNotIn("%d ms" % row_durations("nav.push")[1], bold)

    def test_each_group_says_how_many_cards_it_holds(self):
        groups = mp.group_cards(self.spec)
        for group in groups:
            self.assertIn('data-group="%s" data-cards="%d"' % (group["name"], len(group["props"])),
                          self.page)

    def test_a_lone_card_takes_the_row_and_a_pair_keeps_the_grid(self):
        css = re.search(r"<style>(.*?)</style>", self.page, re.S).group(1)
        self.assertIn('.group[data-cards="1"] .grid', css)
        self.assertIn('.group[data-cards="1"] .card', css)
        self.assertIn('"stage nums"', css)
        # only the single-card rule is added: the three-column grid is untouched
        self.assertIn(".grid{display:grid;gap:20px;grid-template-columns:repeat(3,minmax(0,1fr))}", css)
        self.assertEqual(css.count('data-cards="1"'), css.count('.group[data-cards="1"]'))

    def test_the_summary_panel_and_its_two_ways_out_are_on_the_page(self):
        for needed in ('class="summary"', 'id="summary-body"', 'id="summary-count"',
                       'id="copy"', 'id="select-text"', 'id="summary-text"'):
            self.assertIn(needed, self.page)

    def test_the_copy_text_is_grouped_and_names_the_mode_of_each_card(self):
        js = self.page.split("<script>")[-1]
        for needed in ("summaryText", "byGroup", "c.line()", "spec.defaultMode", "spec.theme"):
            self.assertIn(needed, js)

    def test_every_mode_is_resolved_before_the_page_is_written(self):
        payload = json.loads(re.search(r'id="spec">(.*?)</script>', self.page, re.S).group(1))
        for prop in payload["proposals"]:
            self.assertEqual(sorted(prop["modes"]), ["bold", "calm", "medium"])
            for mode, body in prop["modes"].items():
                self.assertTrue("numbers" in body or "unavailable" in body,
                                "%s/%s resolves to nothing" % (prop["id"], mode))

    def test_choosing_a_mode_or_a_theme_does_not_clear_what_was_ticked(self):
        js = self.page.split("<script>")[-1]
        self.assertIn('this.root.classList.toggle("chosen", on)', js)
        start = js.index("Card.prototype.setMode = function")
        set_mode = js[start:js.index("\n  };", start)]
        self.assertNotIn("chosen", set_mode, "a mode switch must not touch what was ticked")
        self.assertNotIn("innerHTML = \"\"", set_mode)
        self.assertIn("App.refreshSummary();", set_mode)

    def test_the_page_starts_with_full_motion_and_never_asks_the_platform(self):
        self.assertNotIn("matchMedia", self.page)
        self.assertNotIn("@media (prefers-reduced-motion", self.page)
        self.assertIn("Reduced motion (preview only)", self.page)
        self.assertIn("this.reduced = false;", self.page)
        self.assertIn("The page always starts with full motion", self.page)

    def test_the_motion_is_wired_with_longhands_so_a_mode_can_change_it(self):
        css = re.search(r"<style>(.*?)</style>", self.page, re.S).group(1)
        for shorthand in re.findall(r"(?<![\w-])(transition|animation)\s*:([^;}]+)", css):
            self.assertNotIn("var(", shorthand[1],
                             "a shorthand with var() cannot be changed per card")
        self.assertIn("transition-property:", css)
        self.assertIn("transition-duration:", css)


if __name__ == "__main__":
    unittest.main()
