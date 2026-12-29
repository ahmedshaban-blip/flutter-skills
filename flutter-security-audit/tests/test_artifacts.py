"""The artifact scan and the three tool adapters, without the tools installed."""

import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import artifact  # noqa: E402
from project import Project  # noqa: E402

CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")

# Assembled, so this file holds no secret-shaped literal of its own.
KEY_SHAPE = b"sk_" + b"live_" + b"51H8xQ2eZvKYlo2C3fD"


def make_artifact(directory, with_secret=True):
    path = Path(directory) / "app.apk"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"<manifest/>")
        archive.writestr("assets/flutter_assets/AssetManifest.json", b"{}")
        if with_secret:
            archive.writestr("classes.dex", b"\x00\x01" + KEY_SHAPE + b"\x00")
            archive.writestr("assets/key.properties", b"storePassword=demo\n")
    return path


class ArtifactTest(unittest.TestCase):
    def test_no_artifact_means_no_artifact_scan(self):
        self.assertIsNone(artifact.scan(CLEAN))

    def test_a_secret_in_the_artifact_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
            project.artifact = str(make_artifact(tmp))
            found = artifact.scan(project)
        checks = set(item["check"] for item in found)
        self.assertIn("ST-01", checks)
        self.assertIn("ST-02", checks)

    def test_the_value_is_never_stored(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
            project.artifact = str(make_artifact(tmp))
            blob = json.dumps(artifact.scan(project))
        self.assertNotIn(KEY_SHAPE.decode(), blob)

    def test_a_clean_artifact_finds_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
            project.artifact = str(make_artifact(tmp, with_secret=False))
            self.assertEqual(artifact.scan(project), [])

    def test_an_unreadable_artifact_is_blocked_not_passed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.apk"
            path.write_bytes(b"not a zip")
            project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
            project.artifact = str(path)
            found = artifact.scan(project)
        self.assertTrue(found[0].get("blocked"))

    def test_a_finding_is_filtered_by_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
            project.artifact = str(make_artifact(tmp))
            only = artifact.for_check(project, "ST-02")
        self.assertTrue(only)
        self.assertEqual(set(item["check"] for item in only), {"ST-02"})
