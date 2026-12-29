"""Rule checks: versions, imports, honest scope, caps, verification, policy."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
EXAMPLES = SKILL_DIR / "examples"
SNIPPET = re.compile(r"```dart\n(.*?)```", re.S)
VERSION = re.compile(r"\b\d+\.\d+\.\d+\b")

# Read from pub.dev on this date. A version the skill states that is not in
# this table, or a table that disagrees with it, fails.
CHECKED = "2026-12-29"
CURRENT = {
    "google_mobile_ads": "9.3.0",
    "unity_ads_plugin": "0.7.0",
    "applovin_max": "4.6.4",
    "facebook_audience_network": "1.0.1",
    "app_tracking_transparency": "2.0.7",
}
SDK_VERSIONS = {"3.38.1"}


def read(path):
    return path.read_text(encoding="utf-8")


class VersionTest(unittest.TestCase):
    def test_the_table_matches_what_was_checked(self):
        body = read(REF_DIR / "versions.md")
        self.assertIn(CHECKED, body)
        stated = dict(re.findall(r"\| `([\w_]+)` \| (\d+\.\d+\.\d+)", body))
        self.assertEqual(stated, CURRENT, "the version table drifted from the check date")

    def test_no_version_anywhere_else(self):
        allowed = set(CURRENT.values()) | SDK_VERSIONS
        for page in [SKILL] + sorted(REF_DIR.glob("*.md")):
            for found in VERSION.findall(read(page)):
                self.assertIn(found, allowed, "%s states %s" % (page.name, found))

    def test_the_check_step_exists(self):
        body = read(REF_DIR / "versions.md")
        self.assertIn("read the version at the top", body)
        self.assertIn("never quote a version you did not read today", body.lower())


class ImportTest(unittest.TestCase):
    ALLOWED = ("dart:", "package:flutter/", "package:google_mobile_ads/")

    def test_examples_import_only_what_the_plan_adds(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            for line in read(page).splitlines():
                if not line.startswith("import "):
                    continue
                target = line.split("'")[1]
                if target.startswith(self.ALLOWED) or target.endswith(".dart"):
                    continue
                self.fail("%s imports %s" % (page.name, target))

    def test_the_plan_names_the_package(self):
        skill = read(SKILL)
        self.assertIn("google_mobile_ads", skill)
        self.assertIn("Add only the SDK the plan needs", read(REF_DIR / "platform-setup.md"))

    def test_no_example_imports_an_unimplemented_network(self):
        for page in sorted(EXAMPLES.glob("*.dart")):
            body = read(page)
            for package in ("unity_ads_plugin", "applovin_max", "facebook_audience_network"):
                self.assertNotIn(package, body, page.name)


class HonestScopeTest(unittest.TestCase):
    def test_each_network_says_what_ships(self):
        body = read(REF_DIR / "decisions.md")
        self.assertGreaterEqual(body.count("no implementation ships"), 2)
        self.assertIn("Unity Ads", body)
        self.assertIn("AppLovin MAX", body)
        self.assertIn("no usable Flutter SDK", body)
        self.assertIn("Meta", body)

    def test_the_skill_says_it_out_loud(self):
        skill = read(SKILL)
        self.assertIn("no implementation ships", skill)
        self.assertIn("A network with no adapter is labelled as planned", skill)

    def test_the_mediator_decision_test_exists(self):
        body = read(REF_DIR / "decisions.md")
        self.assertIn("Any \"yes\" below means a mediator", body)
        self.assertIn("Wiring four SDKs by hand", body)

    def test_platforms_are_stated(self):
        self.assertIn("Android and iOS only", read(SKILL))
        self.assertIn("does not support web or desktop", read(REF_DIR / "platform-setup.md"))


class CapTest(unittest.TestCase):
    def test_the_cap_is_his_choice(self):
        body = read(REF_DIR / "formats.md")
        self.assertIn("his choice", body)
        self.assertIn("no default", body.lower())
        self.assertNotIn("recommend 2", body.lower())
        self.assertIn("The frequency cap is **his choice**", read(SKILL))


class VerificationTest(unittest.TestCase):
    def test_a_failed_fill_is_explained(self):
        body = read(REF_DIR / "verification.md")
        for code in ("| 1 |", "| 3 |", "no fill", "invalid request"):
            self.assertIn(code, body)
        self.assertIn("Test Ad", body)
        self.assertIn("openDebugMenu", body)

    def test_it_says_what_proves_nothing(self):
        self.assertIn("What proves nothing", read(REF_DIR / "verification.md"))


class PolicyTest(unittest.TestCase):
    def test_the_gates_are_real(self):
        body = read(REF_DIR / "policy-gates.md")
        for phrase in ("Families policy", "ageRestrictedTreatment", "invalid traffic", "app-ads.txt"):
            self.assertIn(phrase, body)

    def test_skadnetwork_points_at_the_live_list(self):
        body = read(REF_DIR / "platform-setup.md")
        self.assertIn("https://developers.google.com/admob/ios/privacy/strategies", body)
        self.assertIn("full", body)

    def test_no_partial_skadnetwork_list_ships(self):
        for page in [SKILL] + sorted(REF_DIR.glob("*.md")):
            self.assertNotIn("skadnetwork</string>", read(page), page.name)


class CostTest(unittest.TestCase):
    def test_one_short_snippet_per_reference(self):
        for page in sorted(REF_DIR.glob("*.md")):
            blocks = SNIPPET.findall(read(page))
            self.assertLessEqual(len(blocks), 1, "%s has %d dart snippets" % (page.name, len(blocks)))
            for block in blocks:
                self.assertLessEqual(len(block.splitlines()), 18, page.name)


if __name__ == "__main__":
    unittest.main()
