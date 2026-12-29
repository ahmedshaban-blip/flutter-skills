"""The pre-flight proves the preventions in a project, and the skill runs it in both modes."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
EXAMPLES = SKILL_DIR / "examples"
PREFLIGHT = SKILL_DIR / "scripts" / "preflight.py"
EMPTY_IDS = "const Map<String, String> PRODUCTION_IDS = {};"
FILLED_IDS = "const Map<String, String> PRODUCTION_IDS = {'banner:home': 'x'};"


def read(path):
    return path.read_text(encoding="utf-8")


def example(name):
    return read(EXAMPLES / name)


class PreflightTest(unittest.TestCase):
    def project(self, break_it=False):
        root = Path(tempfile.mkdtemp())
        ads = root / "lib" / "ads"
        ads.mkdir(parents=True)
        (root / "android" / "app" / "src" / "main").mkdir(parents=True)
        (root / "ios" / "Runner").mkdir(parents=True)
        for name in ("ad_types", "ad_gate", "ad_core", "ad_calls", "ad_slot"):
            (ads / ("%s.dart" % name)).write_text(example("%s.dart" % name))
        types = ads / "ad_types.dart"
        types.write_text(types.read_text().replace(EMPTY_IDS, FILLED_IDS))
        (ads / "consent_gate.dart").write_text(
            "Future<void> start() async { if (await canRequestAds()) {} }\n"
            "Future<void> options() => showPrivacyOptionsForm(onError: (e) {});\n")
        (root / "test").mkdir(parents=True)
        (root / "test" / "flow_test.dart").write_text(
            "void main() { test('the flow works with ads off', () { AdCore.instance; }); }\n")
        (ads / "startup.dart").write_text(
            "void boot() { WidgetsBinding.instance.addPostFrameCallback((_) {}); }\n")
        (root / "android/app/src/main/AndroidManifest.xml").write_text(
            '<manifest><uses-permission android:name="android.permission.INTERNET"/>'
            '<application><activity android:name=".MainActivity" android:exported="true">'
            '<meta-data android:name="com.google.android.gms.ads.APPLICATION_ID"'
            ' android:value="ca-app-pub-1~2"/></activity></application></manifest>\n')
        (root / "ios/Runner/Info.plist").write_text(
            "<plist><dict><key>SKAdNetworkItems</key><array/></dict></plist>\n")
        if break_it:
            gate = ads / "ad_gate.dart"
            gate.write_text(gate.read_text().replace("Future<bool> waitUntilReady",
                                                      "Future<bool> neverCalled"))
        return root

    def run_it(self, root):
        return subprocess.run([sys.executable, str(PREFLIGHT), "--root", str(root)],
                              capture_output=True, text=True)

    def test_a_finished_project_passes(self):
        root = self.project()
        try:
            result = self.run_it(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("MISSING", result.stdout)
            for cid in ("A1", "A2", "A3", "A5", "A7", "B6", "E1", "G2"):
                self.assertRegex(result.stdout, r"PASS\s+%s " % cid)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_a_removed_prevention_is_a_missing_line(self):
        root = self.project(break_it=True)
        try:
            result = self.run_it(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("MISSING A1", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_the_script_is_read_only_and_carries_no_version(self):
        body = read(PREFLIGHT)
        for verb in ("write_text", "unlink", "rmtree", "open("):
            self.assertNotIn(verb, body, "the pre-flight writes: %s" % verb)
        self.assertIsNone(re.search(r"\b\d+\.\d+\.\d+\b", body))


class WiringTest(unittest.TestCase):
    def test_the_skill_runs_the_preflight_in_both_modes(self):
        skill = read(SKILL)
        self.assertIn("python3 scripts/preflight.py --root <project>", skill)
        self.assertIn("in both modes", skill)
        self.assertIn("references/no-show.md", skill)

    def test_the_skill_forbids_a_silent_drop(self):
        skill = read(SKILL)
        self.assertIn("A request is never dropped, and a block is never silent", skill)
        self.assertIn("Every cause of an ad that does not show is prevented in code", skill)

    def test_audit_points_at_the_same_cases(self):
        self.assertIn("no-show.md", read(SKILL_DIR / "references" / "audit.md"))

    def test_the_skill_stays_english_and_replies_in_his_language(self):
        self.assertIn("Reply in his language", read(SKILL))


if __name__ == "__main__":
    unittest.main()
