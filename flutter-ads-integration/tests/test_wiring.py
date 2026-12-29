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
        code = example("screen_usage.dart")
        unlock = code[code.index("unlockHint"):code.index("registerAppOpen")]
        self.assertTrue("showRewarded" in unlock)
        self.assertFalse("showInterstitial" in unlock, "the rewarded trigger calls the interstitial method")

    def test_the_interstitial_call_site_stays_interstitial(self):
        code = example("screen_usage.dart")
        block = code[code.index("afterExport"):code.index("unlockHint")]
        self.assertTrue("showInterstitial" in block)
        self.assertFalse("showRewarded" in block)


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
        self.assertEqual(callers, ["admob_adapter.dart"])


class AppOpenTest(unittest.TestCase):
    def test_the_choice_is_offered_and_the_default_is_stated(self):
        skill = read(SKILL)
        self.assertTrue("Cold start only, or also on resume" in skill)
        self.assertTrue("cold start only as the default" in skill)
        self.assertTrue("App open honours the mode he chose" in skill)

    def test_the_code_honours_the_choice(self):
        code = example("admob_app_open.dart")
        self.assertTrue("enum AppOpenMode { coldStartOnly, alsoOnResume }" in code)
        self.assertTrue("appOpenMode == AppOpenMode.alsoOnResume" in code)
        self.assertTrue("const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;" in code)
        self.assertTrue("isFirstLaunch" in code)


if __name__ == "__main__":
    unittest.main()
