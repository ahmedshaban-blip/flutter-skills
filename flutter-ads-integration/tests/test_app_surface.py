"""The app surface: the ad work is additive, and it reaches the app the app's own way."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "app_surface.py"
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


def run(root, base="HEAD"):
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), "--base", base],
                          capture_output=True, text=True)


def repo(files):
    root = Path(tempfile.mkdtemp())
    for name, body in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
    subprocess.run(GIT + ["init", "-q", str(root)], check=True)
    subprocess.run(GIT + ["-C", str(root), "add", "-A"], check=True)
    subprocess.run(GIT + ["-C", str(root), "commit", "-qm", "base"], check=True)
    return root


BASE = {
    "lib/ads/ad_core.dart": "class AdCore { static final instance = AdCore(); }\n",
    "lib/screens/home.dart": "void go() { Navigator.pushNamed(null, '/x'); }\n",
    "pubspec.yaml": "name: app\ndependencies:\n  flutter:\n    sdk: flutter\n",
    "test/flow_test.dart": "void main() { AdCore.instance; }\n",
}


class DiffGuardTest(unittest.TestCase):
    def tearDown(self):
        pass

    def test_an_ad_only_change_passes(self):
        root = repo(BASE)
        try:
            (root / "lib" / "ads" / "ad_slot.dart").write_text("class AdSlot {}\n")
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS    A14", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_a_change_outside_the_surface_fails(self):
        root = repo(BASE)
        try:
            (root / "lib" / "screens" / "home.dart").write_text("void go() {}\n")
            result = run(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("MISSING A14", result.stdout)
            self.assertIn("lib/screens/home.dart", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_a_new_dependency_that_is_not_an_ad_package_fails(self):
        root = repo(BASE)
        try:
            pubspec = root / "pubspec.yaml"
            pubspec.write_text(pubspec.read_text() + "  provider: any\n")
            result = run(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("MISSING B15", result.stdout)
            self.assertIn("provider", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_an_ad_package_is_allowed(self):
        root = repo(BASE)
        try:
            pubspec = root / "pubspec.yaml"
            pubspec.write_text(pubspec.read_text() + "  google_mobile_ads: any\n")
            result = run(root)
            self.assertIn("PASS    B15", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)


class AccessPatternTest(unittest.TestCase):
    def test_a_pattern_the_app_already_uses_passes(self):
        root = repo(dict(BASE, **{"lib/screens/home.dart":
                                  "void go(dynamic c) { context.read<Repo>(); }\n"}))
        try:
            (root / "lib" / "screens" / "detail.dart").write_text(
                "void go(dynamic c) { context.read<AdCore>(); }\n")
            result = run(root)
            self.assertIn("PASS    A12", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_a_provider_the_app_never_registered_fails(self):
        root = repo(BASE)
        try:
            (root / "lib" / "screens" / "detail.dart").write_text(
                "void go(dynamic c) { context.read<AdCore>(); }\n")
            result = run(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("MISSING A12", result.stdout)
            self.assertIn("context.read<", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_the_flow_test_is_required(self):
        root = repo({k: v for k, v in BASE.items() if not k.startswith("test/")})
        try:
            result = run(root)
            self.assertIn("MISSING A16", result.stdout)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_the_manual_answers_are_printed(self):
        root = repo(BASE)
        try:
            result = run(root)
            for cid in ("A13", "C1", "D3", "H7"):
                self.assertRegex(result.stdout, r"MANUAL\s+%s " % cid)
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
