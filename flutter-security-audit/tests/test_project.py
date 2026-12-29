"""Parsers: the platform files, read the same way every time."""

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

from parsers import components, dig, gradle_sdk, manifest_elements, plist  # noqa: E402
from project import Project  # noqa: E402

PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")

MANIFEST = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
  <application android:allowBackup="true">
    <activity android:name=".Main" android:exported="true">
      <intent-filter><action android:name="android.intent.action.MAIN" /></intent-filter>
    </activity>
    <activity android:name=".Open" android:exported="true" />
  </application>
</manifest>"""


class ManifestTest(unittest.TestCase):
    def test_namespaces_are_stripped(self):
        elements = manifest_elements(MANIFEST)
        tags = [tag for tag, _ in elements]
        self.assertIn("application", tags)
        application = [attrs for tag, attrs in elements if tag == "application"][0]
        self.assertEqual(application["allowBackup"], "true")

    def test_broken_xml_returns_nothing_instead_of_raising(self):
        self.assertEqual(manifest_elements("<manifest"), [])

    def test_launcher_is_recognised(self):
        found = dict((item["attrs"].get("name"), item["launcher"]) for item in components(MANIFEST))
        self.assertEqual(found, {".Main": True})

    def test_a_component_without_an_intent_filter_is_not_returned(self):
        self.assertEqual([item["attrs"]["name"] for item in components(MANIFEST)], [".Main"])


class GradleTest(unittest.TestCase):
    def test_integers_are_parsed(self):
        values = gradle_sdk("defaultConfig {\n minSdkVersion 21\n targetSdkVersion 30\n}")
        self.assertEqual(values, {"min": 21, "target": 30})

    def test_a_plugin_token_is_kept_as_text(self):
        values = gradle_sdk("targetSdkVersion flutter.targetSdkVersion")
        self.assertEqual(values["target"], "flutter.targetSdkVersion")

    def test_a_kotlin_style_assignment_is_parsed(self):
        values = gradle_sdk("minSdk = 23\ntargetSdk = 36")
        self.assertEqual(values, {"min": 23, "target": 36})


class PlistTest(unittest.TestCase):
    def test_a_plist_is_read_and_navigated(self):
        path = PLANTED.root / "ios" / "Runner" / "Info.plist"
        data = plist(path.read_bytes())
        self.assertIs(dig(data, "NSAppTransportSecurity", "NSAllowsArbitraryLoads"), True)

    def test_a_clean_plist_has_no_exception(self):
        path = CLEAN.root / "ios" / "Runner" / "Info.plist"
        self.assertIsNone(dig(plist(path.read_bytes()), "NSAppTransportSecurity"))

    def test_broken_plist_returns_empty(self):
        self.assertEqual(plist(b"not a plist"), {})


class IgnoreTest(unittest.TestCase):
    def test_a_gitignored_file_is_known(self):
        self.assertTrue(CLEAN.ignored(CLEAN.root / "key.properties"))

    def test_an_untracked_secret_is_not_ignored_in_the_planted_tree(self):
        self.assertFalse(PLANTED.ignored(PLANTED.root / "key.properties"))


class WalkTest(unittest.TestCase):
    def test_build_and_git_directories_are_skipped(self):
        names = [path.name for path in PLANTED.files()]
        self.assertNotIn(".dart_tool", names)

    def test_generated_dart_is_skipped(self):
        self.assertFalse([p for p in PLANTED.dart() if p.name.endswith(".g.dart")])


if __name__ == "__main__":
    unittest.main()
