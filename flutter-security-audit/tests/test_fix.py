"""The diff guard: a fix may change a value or remove a leak, never behaviour."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import fix  # noqa: E402

PLANTED = SKILL_DIR / "tests" / "fixtures" / "planted"


def diff(path, added=(), removed=()):
    lines = ["--- a/%s" % path, "+++ b/%s" % path, "@@ -1,3 +1,3 @@"]
    lines.extend("-%s" % line for line in removed)
    lines.extend("+%s" % line for line in added)
    return "\n".join(lines)


class AllowsTest(unittest.TestCase):
    def test_removing_a_log_call_is_allowed(self):
        text = diff("lib/core/api.dart", removed=["    print('auth token: $token');"])
        result = fix.check(text, str(PLANTED), "lib/core/api.dart")
        self.assertTrue(result["allowed"], result["reasons"])

    def test_removing_a_clipboard_write_is_allowed(self):
        text = diff("lib/features/account/account_screen.dart",
                    removed=["    Clipboard.setData(ClipboardData(text: sessionToken));"])
        self.assertTrue(fix.check(text, str(PLANTED), "lib/features/account/account_screen.dart")["allowed"])

    def test_changing_a_manifest_value_is_allowed(self):
        text = diff("android/app/src/main/AndroidManifest.xml",
                    added=['        android:allowBackup="false"'],
                    removed=['        android:allowBackup="true"'])
        self.assertTrue(fix.check(text, str(PLANTED), "android/app/src/main/AndroidManifest.xml")["allowed"])

    def test_changing_a_build_command_is_allowed(self):
        text = diff(".github/workflows/release.yml",
                    added=["        run: flutter build apk --release --obfuscate --split-debug-info=build/symbols"],
                    removed=["        run: flutter build apk --release"])
        self.assertTrue(fix.check(text, str(PLANTED), ".github/workflows/release.yml")["allowed"])

    def test_removing_a_weak_crypto_call_is_allowed(self):
        text = diff("lib/core/crypto.dart", removed=["    final encrypter = Encrypter(AES(_key, mode: AESMode.ecb));"])
        self.assertTrue(fix.check(text, str(PLANTED), "lib/core/crypto.dart")["allowed"])


class RefusesTest(unittest.TestCase):
    def test_a_dependency_change_is_refused(self):
        text = diff("pubspec.yaml", added=["  new_package: ^1.0.0"])
        result = fix.check(text, str(PLANTED))
        self.assertFalse(result["allowed"])
        self.assertIn("never edited", " ".join(result["reasons"]))

    def test_a_signing_file_is_refused(self):
        text = diff("key.properties", added=["storePassword=new"])
        result = fix.check(text, str(PLANTED))
        self.assertFalse(result["allowed"])

    def test_a_new_branch_in_dart_is_refused(self):
        text = diff("lib/core/api.dart", added=["    if (token == null) {"])
        result = fix.check(text, str(PLANTED), "lib/core/api.dart")
        self.assertFalse(result["allowed"])
        self.assertIn("changes behaviour", " ".join(result["reasons"]))

    def test_removing_ordinary_code_is_refused(self):
        text = diff("lib/core/api.dart", removed=["    await http.get(Uri.parse('$baseUrl/session'));"])
        result = fix.check(text, str(PLANTED), "lib/core/api.dart")
        self.assertFalse(result["allowed"])
        self.assertIn("not a leak", " ".join(result["reasons"]))

    def test_a_diff_for_another_file_is_refused(self):
        text = diff("lib/core/api.dart", removed=["    print('auth token: $token');"])
        result = fix.check(text, str(PLANTED), "lib/core/pinning.dart")
        self.assertFalse(result["allowed"])

    def test_a_large_change_is_refused(self):
        text = diff("lib/core/api.dart", removed=["    print('x');"] * 14)
        result = fix.check(text, str(PLANTED), "lib/core/api.dart")
        self.assertFalse(result["allowed"])
        self.assertIn("over the limit", " ".join(result["reasons"]))

    def test_a_file_outside_the_project_is_refused(self):
        text = diff("../elsewhere.dart", removed=["    print('x');"])
        result = fix.check(text, str(PLANTED))
        self.assertFalse(result["allowed"])

    def test_an_empty_diff_is_refused(self):
        self.assertFalse(fix.check("", str(PLANTED))["allowed"])


class CliTest(unittest.TestCase):
    def run_cli(self, text, named=None):
        with tempfile.TemporaryDirectory() as tmp:
            patch = Path(tmp) / "fix.patch"
            patch.write_text(text, encoding="utf-8")
            argv = ["--diff", str(patch), "--root", str(str(PLANTED))]
            if named:
                argv += ["--file", named]
            return fix.main(argv)

    def test_exit_zero_when_allowed(self):
        text = diff("lib/core/api.dart", removed=["    print('auth token: $token');"])
        self.assertEqual(self.run_cli(text, "lib/core/api.dart"), 0)

    def test_exit_one_when_refused(self):
        text = diff("pubspec.yaml", added=["  new_package: ^1.0.0"])
        self.assertEqual(self.run_cli(text), 1)

    def test_exit_three_when_the_diff_is_unreadable(self):
        self.assertEqual(fix.main(["--diff", "/nope/missing.patch", "--root", str(str(PLANTED))]), 3)


class GuardShapeTest(unittest.TestCase):
    def test_the_limits_are_named(self):
        self.assertEqual(fix.MAX_CHANGED_LINES, 12)
        self.assertEqual(fix.MAX_HUNKS, 2)

    def test_the_forbidden_list_covers_dependencies_and_keys(self):
        for name in ("pubspec.yaml", "pubspec.lock", "key.properties", ".env"):
            self.assertIn(name, fix.FORBIDDEN_NAMES)
        for suffix in (".jks", ".keystore", ".p12", ".pem"):
            self.assertIn(suffix, fix.FORBIDDEN_SUFFIXES)


if __name__ == "__main__":
    unittest.main()
