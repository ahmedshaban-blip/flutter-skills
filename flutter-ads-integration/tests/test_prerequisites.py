"""The prerequisite checklist: exhaustive, ordered, and it never invents a value."""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
PRE = SKILL_DIR / "references" / "prerequisites.md"


def read(path):
    return path.read_text(encoding="utf-8")


class ScopeTest(unittest.TestCase):
    def test_it_covers_mobile_and_web(self):
        body = read(PRE)
        for heading in ("Mobile: AdMob", "Web: AdSense", "Web: Ad Manager instead"):
            self.assertTrue(heading in body, "missing section: %s" % heading)

    def test_every_web_item_is_there(self):
        body = read(PRE)
        for phrase in ("Add the site", "Verify ownership", "review status", "publisher ID",
                       "data-ad-slot", "script tag", "ads.txt", "consent message", "policy centre"):
            self.assertTrue(phrase in body, "missing item: %s" % phrase)

    def test_every_mobile_item_is_there(self):
        body = read(PRE)
        for phrase in ("AdMob app ID", "One ad unit per format", "payment profile", "test ad unit IDs"):
            self.assertTrue(phrase in body, "missing item: %s" % phrase)

    def test_ad_manager_is_covered(self):
        body = read(PRE)
        for phrase in ("network code", "Inventory", "GPT tag"):
            self.assertTrue(phrase in body, "missing item: %s" % phrase)


class PageTest(unittest.TestCase):
    def test_the_exact_pages_are_named(self):
        body = read(PRE)
        for url in ("https://apps.admob.com",
                    "https://adsense.google.com",
                    "https://support.google.com/adsense/answer/7584263",
                    "https://support.google.com/adsense/answer/105516",
                    "https://support.google.com/adsense/answer/12171612",
                    "https://support.google.com/adsense/answer/10502938",
                    "https://support.google.com/admanager/answer/7674889",
                    "https://support.google.com/admanager/answer/10477477",
                    "https://developers.google.com/admob/flutter/test-ads"):
            self.assertTrue(url in body, "missing page: %s" % url)


class NoInventionTest(unittest.TestCase):
    def test_a_missing_value_stops_the_step(self):
        body = read(PRE)
        self.assertTrue("A missing value stops the step" in body)
        self.assertTrue("There is no third option" in body)

    def test_no_placeholder_is_allowed(self):
        body = read(PRE)
        self.assertTrue("Never invent an ID" in body)
        self.assertTrue("no placeholder" in body or "never leave a placeholder" in body)

    def test_the_skill_repeats_the_rule(self):
        skill = read(SKILL_DIR / "SKILL.md")
        self.assertTrue("A missing value stops the step" in skill)
        self.assertTrue("No invented ID and no real-looking placeholder" in skill)

    def test_the_skill_points_at_the_checklist(self):
        self.assertTrue("prerequisites.md" in read(SKILL_DIR / "SKILL.md"))


if __name__ == "__main__":
    unittest.main()
