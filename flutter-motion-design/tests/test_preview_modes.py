"""A mode is a pace, not a clock: switching it has to change the motion.

The bug these lock down: the card's own Calm | Medium | Bold buttons were drawn
disabled, and the toolbar's switch changed only the duration, so a Bold card ran
Medium's 16 px rise for longer. A mode now reaches the duration, the curve, the
travel, the scale, the stagger and the exit, and the page animates from it.
"""
import json
import re
import unittest

import preview_fixtures as fx

mp = fx.mp
example_raw = fx.example_raw
build_page = fx.build_page
minimal = fx.minimal


def payloads(prop):
    return prop.get("modes") or mp.mode_payloads(prop)


def card_html(page, prop_id):
    start = page.index('data-proposal="%s"' % prop_id)
    return page[start:page.index("</article>", start)]


def button(html, mode):
    return re.search(r'<button type="button" data-mode="%s"[^>]*>' % mode, html).group(0)


class PolicyTableTest(unittest.TestCase):
    def test_the_three_modes_come_from_policy(self):
        calm, medium, bold = (mp.mode_numbers(m) for m in mp.MODES)
        self.assertEqual((calm["travel"], calm["scale"], calm["stagger"]), (8.0, 0.96, 0.0))
        self.assertEqual((medium["travel"], medium["scale"], medium["stagger"]), (16.0, 0.92, 35.0))
        self.assertEqual((bold["travel"], bold["scale"], bold["stagger"]), (32.0, 0.80, 70.0))
        self.assertEqual((calm["staggerMax"], medium["staggerMax"], bold["staggerMax"]), (1, 5, 6))

    def test_the_exit_comes_from_policy_too(self):
        self.assertEqual([mp.mode_numbers(m)["exit"] for m in mp.MODES], [200.0, 400.0, 800.0])


class GeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = mp.normalize(example_raw())
        cls.by_id = {p["id"]: p for p in cls.spec["proposals"]}

    def test_travel_and_stagger_follow_the_mode(self):
        modes = payloads(self.by_id["rows-in"])
        self.assertEqual(modes["medium"]["duration"], 450)
        self.assertEqual(modes["bold"]["duration"], 900)
        self.assertEqual(modes["medium"]["motion"]["from"]["y"], 16)
        self.assertEqual(modes["bold"]["motion"]["from"]["y"], 32)
        self.assertEqual(modes["medium"]["motion"]["stagger"], 35)
        self.assertEqual(modes["bold"]["motion"]["stagger"], 70)
        self.assertTrue(modes["calm"]["unavailable"])

    def test_the_scale_change_follows_the_mode(self):
        modes = payloads(self.by_id["dialog-in"])
        self.assertEqual(modes["calm"]["motion"]["from"]["scale"], 0.96)
        self.assertEqual(modes["medium"]["motion"]["from"]["scale"], 0.92)
        self.assertEqual(modes["bold"]["motion"]["from"]["scale"], 0.8)

    def test_a_spec_number_moves_with_the_pace_and_stops_at_policys_cap(self):
        # brand-in is authored at 0.9 in medium; policy's own 0.96 caps it in calm
        # and 0.80 caps it in bold, so the card never crosses policy's numbers.
        modes = payloads(self.by_id["brand-in"])
        self.assertEqual(modes["calm"]["motion"]["from"]["scale"], 0.96)
        self.assertEqual(modes["bold"]["motion"]["from"]["scale"], 0.8)
        self.assertEqual(modes["calm"]["motion"]["stagger"], 0)
        self.assertEqual(modes["bold"]["motion"]["stagger"], 440)

    def test_no_two_modes_are_the_same_motion(self):
        for prop in self.spec["proposals"]:
            seen = {}
            for mode, payload in payloads(prop).items():
                if payload.get("unavailable"):
                    continue
                fingerprint = (payload["duration"], payload["curveLabel"],
                               json.dumps(payload["motion"], sort_keys=True))
                self.assertNotIn(fingerprint, seen, "%s: %s and %s would be the same motion"
                                 % (prop["id"], seen.get(fingerprint), mode))
                seen[fingerprint] = mode

    def test_the_numbers_and_the_dart_are_the_modes_own(self):
        for prop in self.spec["proposals"]:
            for mode, payload in payloads(prop).items():
                if payload.get("unavailable"):
                    self.assertNotIn("numbers", payload)
                    continue
                rows = dict(payload["numbers"])
                self.assertIn("<b>%d ms</b>" % payload["duration"], rows["Duration"])
                self.assertIn("· %s ·" % mode, rows["Row"])
                if payload["curve"]["kind"] == "cubic":
                    self.assertIn("milliseconds: %d" % payload["duration"], payload["dart"])

    def test_the_static_numbers_are_the_cards_own_mode(self):
        for prop in self.spec["proposals"]:
            own = payloads(prop)[prop["mode"]]
            self.assertEqual([list(r) for r in mp.motion_numbers(prop)],
                             [list(r) for r in own["numbers"]])


class ButtonsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = mp.normalize(example_raw())
        cls.page = mp.render(cls.spec)

    def test_every_card_carries_its_modes(self):
        self.assertEqual([p["id"] for p in self.spec["proposals"] if "modes" not in p], [])

    def test_a_mode_the_row_uses_is_clickable(self):
        for prop in self.spec["proposals"]:
            html = card_html(self.page, prop["id"])
            for mode, payload in payloads(prop).items():
                tag = button(html, mode)
                self.assertEqual(bool(payload.get("unavailable")), " disabled" in tag,
                                 "%s/%s: %s" % (prop["id"], mode, tag))

    def test_the_toolbar_and_the_cards_are_both_wired(self):
        self.assertIn('data-global-mode="calm"', self.page)
        self.assertIn("data-mode-note", self.page)


class ExitTest(unittest.TestCase):
    def test_the_exit_duration_scales_with_the_mode(self):
        raw = minimal()
        raw["proposals"][0]["exit"] = {"duration": 400, "curve": "easeOutCubic"}
        modes = payloads(mp.normalize(raw)["proposals"][0])
        self.assertEqual([modes[m]["exit"]["duration"] for m in mp.MODES], [200, 400, 800])


class PageReadsTheModeTest(unittest.TestCase):
    def test_the_page_animates_from_the_modes_geometry(self):
        page = build_page(minimal())
        self.assertIn("this.geom = payload.motion", page)
        self.assertIn("Card.prototype.motion = function () { return this.geom", page)

    def test_speed_is_still_a_multiplier_on_top(self):
        self.assertIn("(now - self.t0) * self.speed", build_page(minimal()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
