"""Every check fires on the planted fixture and stays quiet on the clean twin."""

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import catalog  # noqa: E402
import checks_build  # noqa: E402
import checks_network  # noqa: E402
import checks_platform  # noqa: E402
import checks_storage  # noqa: E402
from project import Project  # noqa: E402

RUNNERS = {}
for module in (checks_storage, checks_network, checks_platform, checks_build):
    RUNNERS.update(module.RUNNERS)

PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")


def findings(project, check_id):
    return [item for item in RUNNERS[check_id](project) if not item.get("blocked")]


class CatalogueTest(unittest.TestCase):
    def test_every_check_has_its_ids(self):
        self.assertEqual(len(catalog.CHECKS), 12)
        for check_id, entry in catalog.CHECKS.items():
            self.assertRegex(entry["control"], r"^MASVS-[A-Z]+-\d$", check_id)
            self.assertRegex(entry["maswe"], r"^MASWE-\d{4}$", check_id)
            self.assertRegex(entry["top10"], r"^M\d{1,2}$", check_id)
            self.assertIn(entry["profile"], catalog.PROFILES)
            self.assertIn(entry["group"], catalog.GROUPS)

    def test_every_check_has_a_runner(self):
        self.assertEqual(sorted(RUNNERS), sorted(catalog.CHECKS))


class FiresTest(unittest.TestCase):
    def test_each_check_fires_on_the_planted_fixture(self):
        for check_id in catalog.CHECKS:
            self.assertTrue(findings(PLANTED, check_id), "%s did not fire" % check_id)

    def test_no_check_fires_on_the_clean_twin(self):
        for check_id in catalog.CHECKS:
            self.assertEqual(findings(CLEAN, check_id), [], "%s fired on the clean twin" % check_id)

    def test_every_finding_carries_evidence(self):
        for check_id in catalog.CHECKS:
            for finding in findings(PLANTED, check_id):
                self.assertTrue(finding["evidence"], check_id)
                self.assertIn("file", finding["evidence"][0])
                self.assertIn("line", finding["evidence"][0])

    def test_every_finding_carries_the_three_ids(self):
        for check_id in catalog.CHECKS:
            for finding in findings(PLANTED, check_id):
                for field in ("control", "maswe", "top10", "profile", "impact", "fix"):
                    self.assertTrue(finding[field], "%s missing %s" % (check_id, field))

    def test_confidence_is_one_of_two_labels(self):
        for check_id in catalog.CHECKS:
            for finding in findings(PLANTED, check_id):
                self.assertIn(finding["confidence"], ("verified", "suspected"))


class ShapeTest(unittest.TestCase):
    def test_planted_critical_findings_are_the_dangerous_ones(self):
        critical = set()
        for check_id in catalog.CHECKS:
            for finding in findings(PLANTED, check_id):
                if finding["severity"] == "Critical":
                    critical.add(check_id)
        self.assertEqual(critical, {"ST-01", "ST-02", "NW-02"})

    def test_launcher_activity_is_not_reported(self):
        titles = [finding["title"] for finding in findings(PLANTED, "PL-01")]
        self.assertTrue(any("DeepLinkActivity" in title for title in titles))
        self.assertFalse(any("MainActivity" in title for title in titles))

    def test_backup_default_is_labelled_suspected(self):
        for finding in findings(PLANTED, "ST-07"):
            if "default" in finding["title"]:
                self.assertEqual(finding["confidence"], "suspected")

    def test_rs01_names_the_missing_flag(self):
        titles = [finding["title"] for finding in findings(PLANTED, "RS-01")]
        self.assertTrue(any("--obfuscate" in title for title in titles))


if __name__ == "__main__":
    unittest.main()
