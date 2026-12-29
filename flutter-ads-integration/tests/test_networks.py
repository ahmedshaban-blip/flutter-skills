"""The network step: one or several, one controller, and no AdMob assumption."""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
NETWORKS = SKILL_DIR / "references" / "networks.md"
MEDIATION = SKILL_DIR / "references" / "mediation.md"
PRE = SKILL_DIR / "references" / "prerequisites.md"
EXAMPLES = SKILL_DIR / "examples"


def read(path):
    return path.read_text(encoding="utf-8")


class OrderTest(unittest.TestCase):
    def test_the_network_step_sits_between_platform_and_level(self):
        skill = read(SKILL)
        platform = skill.index("## Step 1 - Platform")
        network = skill.index("## Step 2 - Network")
        level = skill.index("## Step 3 - Ad intensity")
        self.assertLess(platform, network)
        self.assertLess(network, level)

    def test_it_takes_one_or_several(self):
        self.assertTrue("whether one or several" in read(SKILL))
        self.assertTrue("one or several" in read(NETWORKS))

    def test_the_answer_space_is_three_shapes(self):
        skill = read(SKILL)
        self.assertTrue("the answer space is exactly three" in skill)
        self.assertTrue("Name which shape you are building before building it" in skill)


class RouteTest(unittest.TestCase):
    def test_every_route_is_offered(self):
        skill = read(SKILL)
        for route in ("AdMob with mediation", "AppLovin MAX", "Unity LevelPlay",
                      "Unity Ads standalone", "Start.io"):
            self.assertTrue(route in skill, "missing route: %s" % route)

    def test_every_route_names_its_package(self):
        body = read(NETWORKS)
        for package in ("google_mobile_ads", "applovin_max", "unity_levelplay_mediation",
                        "unity_ads_plugin", "startapp_sdk"):
            self.assertTrue(package in body, "missing package: %s" % package)

    def test_each_route_has_its_own_prerequisites(self):
        body = read(PRE)
        for heading in ("Mobile: AdMob", "Mobile: Unity Ads, standalone",
                        "Mobile: Unity LevelPlay, standalone",
                        "Mobile: AppLovin MAX, standalone", "Mobile: Start.io, standalone",
                        "Mobile: mediation groups"):
            self.assertTrue(heading in body, "missing section: %s" % heading)

    def test_mediation_ships_the_official_adapters(self):
        body = read(MEDIATION)
        for package in ("gma_mediation_unity", "gma_mediation_applovin", "gma_mediation_meta"):
            self.assertTrue(package in body, package)
        self.assertTrue("No Dart code per partner" in body)

    def test_mediation_says_the_group_and_the_consent_list(self):
        body = read(MEDIATION)
        self.assertTrue("mediation group per AdMob ad unit per format" in body)
        self.assertTrue("GDPR ad partners list" in body)


class AccountTest(unittest.TestCase):
    def test_admob_availability_is_not_a_question(self):
        skill = read(SKILL)
        self.assertTrue("Do not ask whether AdMob is available" in skill)
        self.assertTrue("Do not ask whether AdMob is available" in read(NETWORKS))

    def test_a_bad_account_switches_the_base_and_reads_googles_docs(self):
        body = read(NETWORKS)
        self.assertTrue("account problem and not a code problem" in body)
        self.assertTrue("suspended" in body and "rejected" in body)
        self.assertTrue("read Google's current pages at run time" in body)
        self.assertTrue("Never give appeal or policy advice from memory" in body)

    def test_no_code_routes_around_a_disabled_account(self):
        body = read(NETWORKS)
        self.assertTrue("routes around a disabled account" in body)
        self.assertTrue("policy breach" in body)

    def test_the_skill_repeats_the_rule(self):
        self.assertTrue("AdMob is one implementer, not the base" in read(SKILL))


class ExtendTest(unittest.TestCase):
    def test_adding_a_network_is_one_file_plus_one_entry(self):
        skill = read(SKILL)
        self.assertTrue("One network is one adapter file" in skill)
        body = read(NETWORKS)
        self.assertTrue("Extending this skill with another network" in body)
        self.assertTrue("No change to the core" in body)

    def test_the_core_stays_network_agnostic(self):
        core = read(EXAMPLES / "ad_core.dart")
        for package in ("google_mobile_ads", "applovin_max", "unity_levelplay_mediation",
                        "unity_ads_plugin", "startapp_sdk"):
            self.assertFalse(package in core, "the core imports %s" % package)

    def test_a_stale_package_is_reported_not_recommended(self):
        body = read(NETWORKS)
        self.assertTrue("stale or unmaintained" in body)
        self.assertTrue("never quietly recommended" in body)

    def test_each_adapter_declares_only_its_own_formats(self):
        # Unity Ads through unity_ads_plugin: three formats, no native.
        unity = read(EXAMPLES / "unity_ads_adapter.dart")
        self.assertTrue("AdFormat.banner, AdFormat.interstitial, AdFormat.rewarded}" in unity)
        self.assertFalse("AdFormat.native" in unity)
        self.assertFalse("AdFormat.appOpen" in unity)
        # LevelPlay is the Unity route that carries native, and it has no app open.
        levelplay = read(EXAMPLES / "levelplay_adapter.dart")
        self.assertTrue("AdFormat.native" in levelplay)
        self.assertFalse("AdFormat.appOpen" in levelplay)
        # MAX exposes native and app open in its own package, so the adapter does too.
        max_adapter = read(EXAMPLES / "applovin_adapter.dart")
        self.assertTrue("AdFormat.native" in max_adapter)
        self.assertTrue("AdFormat.appOpen" in max_adapter)
        # Start.io has native and no app open: its start is a splash ad, not a request.
        startio = read(EXAMPLES / "startio_adapter.dart")
        self.assertTrue("AdFormat.native" in startio)
        self.assertFalse("AdFormat.appOpen" in startio)

    def test_the_matrix_names_both_the_network_and_the_package(self):
        body = read(NETWORKS)
        self.assertTrue("In the network" in body)
        self.assertTrue("Direct Flutter package" in body)
        self.assertTrue("Through the AdMob adapter" in body)
        for page in ("https://developers.google.com/admob/flutter/mediation/unity",
                     "https://developers.google.com/admob/flutter/mediation/applovin",
                     "https://developers.google.com/admob/flutter/mediation/meta",
                     "https://pub.dev/packages/unity_levelplay_mediation",
                     "https://support.start.io/hc/en-us/articles/4414596841618-Flutter-Integration"):
            self.assertTrue(page in body, "the matrix does not name %s" % page)

    def test_no_page_says_a_network_lacks_native(self):
        # The regression this PR exists for: the gap was in the adapters.
        for page in ("networks.md", "formats.md", "decisions.md"):
            body = read(SKILL_DIR / "references" / page)
            self.assertFalse("Unity Ads | yes | yes | yes | no" in body, page)
            self.assertFalse("Native | no" in body, page)

    def test_the_unity_reward_is_granted_on_completion(self):
        unity = read(EXAMPLES / "unity_ads_adapter.dart")
        completed = unity.index("onComplete: (p) {")
        reward = unity.index("onReward?.call(1, 'unity')")
        self.assertGreater(reward, completed)
        skipped = unity.index("onSkipped:")
        self.assertGreater(skipped, reward, "the skip path carries the reward")

    def test_the_mediator_has_no_admob(self):
        adapter = read(EXAMPLES / "applovin_adapter.dart")
        self.assertFalse("google_mobile_ads" in adapter)


if __name__ == "__main__":
    unittest.main()
