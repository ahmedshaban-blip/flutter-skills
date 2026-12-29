"""No pinned versions, imports, honest scope, caps, verification, policy."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
EXAMPLES = SKILL_DIR / "examples"
SNIPPET = re.compile(r"```dart\n(.*?)```", re.S)
VERSION = re.compile(r"\b\d+\.\d+\.\d+\b")
MARKDOWN = [SKILL] + sorted(REF_DIR.glob("*.md"))


def read(path):
    return path.read_text(encoding="utf-8")


class NoPinnedVersionTest(unittest.TestCase):
    def test_no_version_string_anywhere(self):
        for page in MARKDOWN:
            found = VERSION.findall(read(page))
            self.assertEqual(found, [], "%s pins %s" % (page.name, found))

    def test_no_version_table(self):
        for page in MARKDOWN:
            for line in read(page).splitlines():
                self.assertIsNone(re.match(r"\|\s*`?\w+`?\s*\|\s*\d+\.\d+", line),
                                  "%s has a version table row" % page.name)

    def test_the_procedure_is_stated(self):
        body = read(REF_DIR / "versions.md")
        for phrase in ("read the version at the top", "changelog", "API reference",
                       "the date you read it", "pub.dev"):
            self.assertTrue(phrase in body, "versions.md is missing: %s" % phrase)

    def test_the_skill_says_it_pins_nothing(self):
        self.assertTrue("No version is pinned" in read(SKILL))
        self.assertTrue("This skill pins no version" in read(REF_DIR / "versions.md"))

    def test_a_number_you_did_not_read_is_not_a_version(self):
        self.assertTrue("A number you did not read today is not a version" in read(REF_DIR / "versions.md"))


class ImportTest(unittest.TestCase):
    ALLOWED = ("dart:", "package:flutter/", "package:google_mobile_ads/", "package:web/")

    def test_examples_import_only_what_the_plan_adds(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            for line in read(page).splitlines():
                if not line.startswith("import "):
                    continue
                target = line.split("'")[1]
                if target.startswith(self.ALLOWED) or target.endswith(".dart"):
                    continue
                self.fail("%s imports %s" % (page.name, target))

    def test_no_example_imports_an_unimplemented_network(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            body = read(page)
            for package in ("unity_ads_plugin", "applovin_max", "facebook_audience_network",
                            "google_adsense"):
                self.assertFalse(package in body, "%s imports %s" % (page.name, package))

    def test_the_mobile_sdk_stays_out_of_the_web_adapter(self):
        self.assertFalse("google_mobile_ads" in read(EXAMPLES / "web_adapter.dart"))


class HonestScopeTest(unittest.TestCase):
    def test_each_network_says_what_ships(self):
        body = read(REF_DIR / "decisions.md")
        self.assertGreaterEqual(body.count("no implementation ships"), 2)
        for name in ("Unity Ads", "AppLovin MAX", "no usable Flutter SDK", "Meta"):
            self.assertTrue(name in body, "decisions.md is missing %s" % name)

    def test_the_web_route_is_not_oversold(self):
        body = read(REF_DIR / "decisions.md")
        self.assertTrue("no official plugin for an ordinary web app" in body)
        web = read(REF_DIR / "web.md")
        for phrase in ("web games", "invitation-only", "google_adsense",
                       "never describe either as an sdk integration"):
            self.assertTrue(phrase in web.lower(), "web.md is missing: %s" % phrase)

    def test_web_prerequisites_come_first(self):
        web = read(REF_DIR / "web.md")
        for phrase in ("approved for it", "ads.txt", "consent"):
            self.assertTrue(phrase in web, "web.md is missing: %s" % phrase)

    def test_the_skill_says_it_out_loud(self):
        skill = read(SKILL)
        self.assertTrue("no implementation ships" in skill)
        self.assertTrue("A network with no adapter is labelled as planned" in skill)

    def test_platforms_are_stated(self):
        self.assertTrue("Android and iOS only" in read(REF_DIR / "platform-setup.md"))
        self.assertTrue("does not support web or desktop" in read(REF_DIR / "platform-setup.md"))

    def test_the_mediator_decision_test_exists(self):
        body = read(REF_DIR / "decisions.md")
        self.assertTrue("Any \"yes\" below means a mediator" in body)
        self.assertTrue("Wiring four SDKs by hand" in body)


class CapTest(unittest.TestCase):
    def test_the_cap_is_his_choice(self):
        body = read(REF_DIR / "formats.md")
        self.assertTrue("his choice" in body)
        self.assertTrue("no default" in body.lower())
        self.assertFalse("recommend 2" in body.lower())
        self.assertTrue("The frequency cap is **his choice**" in read(SKILL))


class VerificationTest(unittest.TestCase):
    def test_a_failed_fill_is_explained(self):
        body = read(REF_DIR / "verification.md")
        for code in ("| 1 |", "| 3 |", "no fill", "invalid request", "Test Ad", "openDebugMenu"):
            self.assertTrue(code in body, "verification.md is missing: %s" % code)

    def test_it_says_what_proves_nothing(self):
        self.assertTrue("What proves nothing" in read(REF_DIR / "verification.md"))


class PolicyTest(unittest.TestCase):
    def test_the_gates_are_real(self):
        body = read(REF_DIR / "policy-gates.md")
        for phrase in ("Families policy", "ageRestrictedTreatment", "invalid traffic", "app-ads.txt"):
            self.assertTrue(phrase in body, "policy-gates.md is missing: %s" % phrase)

    def test_skadnetwork_points_at_the_live_list(self):
        body = read(REF_DIR / "platform-setup.md")
        self.assertTrue("https://developers.google.com/admob/ios/privacy/strategies" in body)
        self.assertTrue("full" in body)

    def test_no_partial_skadnetwork_list_ships(self):
        for page in MARKDOWN:
            self.assertFalse("skadnetwork</string>" in read(page), page.name)


class CostTest(unittest.TestCase):
    def test_one_short_snippet_per_reference(self):
        for page in sorted(REF_DIR.glob("*.md")):
            blocks = SNIPPET.findall(read(page))
            self.assertLessEqual(len(blocks), 1, "%s has %d dart snippets" % (page.name, len(blocks)))
            for block in blocks:
                self.assertLessEqual(len(block.splitlines()), 18, page.name)


if __name__ == "__main__":
    unittest.main()
