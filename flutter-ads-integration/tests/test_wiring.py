"""One method per format, the rewarded call site, one initialization, app open."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
EXAMPLES = SKILL_DIR / "examples"


def read(path):
    return path.read_text(encoding="utf-8")


def example(name):
    return read(EXAMPLES / name)


class FormatTest(unittest.TestCase):
    def rows(self):
        body = read(REF_DIR / "formats.md")
        table = body.split("## One method per format")[1].split("## Load failure")[0]
        return [line for line in table.splitlines() if line.startswith("| ") and "---" not in line][1:]

    def test_one_method_per_format_and_no_sharing(self):
        names = []
        for line in self.rows():
            cells = [cell for cell in line.split("|")[1:-1]]
            self.assertEqual(len(cells), 4, line)
            found = re.findall(r"`((?:load|show|is)[A-Z]\w+)", cells[1] + cells[2] + cells[3])
            self.assertTrue(found, line)
            names.extend(found)
        self.assertEqual(len(self.rows()), 5)
        self.assertEqual(len(names), len(set(names)), "a method name is shared: %s" % names)

    def test_the_rewarded_row_uses_the_rewarded_method(self):
        rewarded = [line for line in self.rows() if line.startswith("| Rewarded")][0]
        self.assertTrue("showRewarded" in rewarded)
        self.assertFalse("showInterstitial" in rewarded, "the rewarded row points at the interstitial method")

    def test_the_rewarded_call_site_is_wired_to_rewarded(self):
        self.assertTrue("A rewarded trigger calls `showRewarded` and nothing else" in read(SKILL))
        code = example("mobile_fullscreen.dart")
        rewarded = code[code.index("} else if (r != null) {"):code.index("} else if (o != null) {")]
        self.assertTrue("onUserEarnedReward" in rewarded)
        self.assertTrue("r.show(" in rewarded)

    def test_each_format_shows_its_own_object(self):
        code = example("mobile_fullscreen.dart")
        interstitial = code[code.index("if (i != null) {"):code.index("} else if (r != null) {")]
        self.assertTrue("i.show()" in interstitial)
        self.assertFalse("onUserEarnedReward" in interstitial, "the interstitial path carries a reward")
        formats = example("ad_calls.dart")
        self.assertTrue("Future<bool> showInterstitial" in formats)
        self.assertTrue("Future<bool> showRewarded" in formats)


class InitializationTest(unittest.TestCase):
    def test_initialization_happens_once(self):
        skill = read(SKILL)
        self.assertTrue("Initialization happens once" in skill)
        self.assertTrue("The consent helper never initializes" in skill)

    def test_the_consent_snippet_never_initializes(self):
        body = read(REF_DIR / "consent.md")
        block = re.search(r"```dart\n(.*?)```", body, re.S).group(1)
        self.assertFalse("MobileAds.instance.initialize" in block, "the consent snippet initializes the SDK")
        self.assertTrue("initializeAds" in block)
        self.assertTrue("called in exactly one place" in body)

    def test_only_the_mobile_adapter_initializes_the_sdk(self):
        callers = [p.name for p in EXAMPLES.glob("*.dart")
                   if "MobileAds.instance.initialize" in read(p)]
        self.assertEqual(callers, ["mobile_ads.dart"])


class AppOpenTest(unittest.TestCase):
    def test_the_choice_is_offered_and_the_default_is_stated(self):
        skill = read(SKILL)
        self.assertTrue("Cold start only, or also on resume" in skill)
        self.assertTrue("cold start only as the default" in skill)
        self.assertTrue("App open honours the mode he chose" in skill)

    def test_the_code_honours_the_choice(self):
        types = example("ad_types.dart")
        core = example("ad_core.dart")
        self.assertTrue("enum AppOpenMode { coldStartOnly, alsoOnResume }" in types)
        self.assertTrue("appOpenMode == AppOpenMode.coldStartOnly" in core)
        self.assertTrue("const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;" in types)
        self.assertTrue("onForeground" in core)


if __name__ == "__main__":
    unittest.main()
