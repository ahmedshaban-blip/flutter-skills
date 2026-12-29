"""The ad-block gate: two signals decide, one never does, and the cache holds.

The detector is Dart and this repo has no Dart toolchain, so these checks read
the shipped file's shape and the reference's rules. The four cases the reference
names are asserted here as structure: the threshold is two, a single signal has
no path to a block, the cache is checked before any probe, and a thrown probe
returns null instead of a block.
"""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
DART = SKILL_DIR / "examples" / "ad_block_detect.dart"
REF = SKILL_DIR / "references" / "ad-block-detection.md"
SKILL = SKILL_DIR / "SKILL.md"


def read(path):
    return path.read_text(encoding="utf-8")


class DecisionShapeTest(unittest.TestCase):
    def test_the_gate_needs_two_signals(self):
        body = read(DART)
        self.assertIn("evidence.agreed >= 2", body, "the threshold is not two")
        self.assertNotIn("agreed >= 1", body, "one signal would be enough")

    def test_the_three_signals_are_named(self):
        body = read(DART)
        for signal in ("sdkNetworkFailure", "dnsBlocked", "vpnOrPrivateDns"):
            self.assertIn(signal, body, signal)

    def test_no_fill_is_never_evidence(self):
        self.assertIn("No fill answers false", read(DART))
        self.assertIn("No fill can never indicate blocking", read(REF))

    def test_a_thrown_probe_does_not_gate(self):
        body = read(DART)
        self.assertIn("catch (_)", body)
        self.assertIn("return null;", body)
        self.assertIn("unobserved, not blocked", body)

    def test_the_cache_is_read_before_any_probe(self):
        body = read(DART)
        self.assertIn("Duration(seconds: 45)", body)
        cache_at = body.index("if (_clock().difference(at) < cacheTtl) return cached;")
        first_probe = body.index("await _gather()")
        self.assertLess(cache_at, first_probe, "the cache is checked after probing")

    def test_a_hint_never_gates_alone(self):
        body = read(DART)
        self.assertIn("A hint on its own never gates", body)
        self.assertIn("A probe that throws or times out is unobserved", body)


class PolicyTest(unittest.TestCase):
    def test_the_four_policies_are_named(self):
        body = read(DART)
        for policy in ("logOnly", "notice", "gateAction", "gateApp"):
            self.assertIn(policy, body, policy)

    def test_the_mobile_default_is_the_gated_action(self):
        self.assertIn("const AdBlockPolicy defaultAdBlockPolicy = AdBlockPolicy.gateAction;", read(DART))
        self.assertIn("Default 3 on mobile", read(REF))

    def test_the_three_follow_up_questions_have_defaults(self):
        body = read(REF)
        self.assertIn("Which action is gated", body)
        self.assertIn("Notice frequency", body)
        self.assertIn("Default every time", body)
        self.assertIn("two automatic attempts", body)

    def test_the_policy_note_is_stated(self):
        body = read(REF)
        self.assertIn("cannot force a user to click an ad", body)
        self.assertIn("reads against the Play line", body)


class ReferenceTest(unittest.TestCase):
    def test_the_reference_is_linked_and_has_a_cost_row(self):
        skill = read(SKILL)
        self.assertIn("[ad-block-detection.md](references/ad-block-detection.md)", skill)
        self.assertIn("Read this when", read(REF))

    def test_the_sources_are_the_primary_ones(self):
        body = read(REF)
        for url in (
            "https://developers.google.com/admob/android/reference/com/google/android/gms/ads/AdRequest",
            "https://developers.google.com/admob/ios/api/reference/Enums/GADErrorCode",
            "https://support.google.com/admob/answer/15090849",
            "https://developer.android.com/reference/android/net/NetworkCapabilities",
            "https://developer.android.com/reference/android/net/LinkProperties",
            "https://developer.apple.com/documentation/networkextension/nevpnmanager",
            "https://support.google.com/googleplay/android-developer/answer/9857753",
            "https://support.google.com/admanager/answer/10954990",
        ):
            self.assertIn(url, body, url)

    def test_the_ios_limit_is_stated(self):
        body = read(REF)
        self.assertIn("iOS has two signals and Android has three", body)
        self.assertIn("entitlement", body)


if __name__ == "__main__":
    unittest.main()
