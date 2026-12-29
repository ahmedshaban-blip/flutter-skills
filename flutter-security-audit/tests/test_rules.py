"""The rules behind the checks: redaction, guards, blocked, and no false positives."""

import json
import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import checks_build  # noqa: E402
import checks_network  # noqa: E402
import checks_storage  # noqa: E402
from project import Project  # noqa: E402

PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
# Assembled from parts, not written out: this is the planted fixture's key, and a
# literal live-shaped string in a test file is itself a secret-scanner finding.
SECRET = "sk_" + "live_" + "51H8xQ2" + "eZvKYlo2C3fD"


class RedactionTest(unittest.TestCase):
    def test_the_secret_value_never_appears_in_the_evidence(self):
        blob = json.dumps(checks_storage.st01(PLANTED))
        self.assertNotIn(SECRET, blob)

    def test_the_location_survives_redaction(self):
        finding = checks_storage.st01(PLANTED)[0]
        self.assertEqual(finding["evidence"][0]["file"], "lib/core/api.dart")
        self.assertGreater(finding["evidence"][0]["line"], 0)


class GuardTest(unittest.TestCase):
    def test_http_in_a_comment_is_not_a_finding(self):
        project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
        self.assertEqual(checks_network.nw03(project), [])

    def test_callback_that_does_not_accept_is_not_a_finding(self):
        project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
        self.assertEqual(checks_network.nw02(project), [])

    def test_placeholder_assignment_is_not_a_finding(self):
        project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
        self.assertEqual(checks_storage.st01(project), [])


class BlockedTest(unittest.TestCase):
    def test_a_target_sdk_from_the_flutter_plugin_is_blocked_not_passed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            android = Path(root) / "android" / "app"
            android.mkdir(parents=True)
            (android / "build.gradle").write_text(
                "android {\n  defaultConfig {\n    targetSdkVersion flutter.targetSdkVersion\n  }\n}\n",
                encoding="utf-8")
            items = checks_build.cd01(Project(root))
        self.assertTrue(items)
        self.assertTrue(items[0].get("blocked"))
        self.assertIn("flutter.targetSdkVersion", items[0]["reason"])

    def test_baseline_names_its_source_and_date(self):
        data = checks_build.baseline()
        self.assertTrue(data["source"].startswith("https://"))
        self.assertIn("checked_on", data)
        self.assertIsInstance(data["target_sdk_minimum"], int)


if __name__ == "__main__":
    unittest.main()
