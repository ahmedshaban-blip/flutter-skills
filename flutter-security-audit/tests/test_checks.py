"""Every check fires on the planted fixture and stays quiet on the clean twin."""

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import catalog  # noqa: E402
import scan  # noqa: E402
from project import Project  # noqa: E402

RUNNERS = scan.RUNNERS
PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")

# A check may report a finding, or say it could not run. Both are honest; a
# silent pass is the one outcome the fixture must not produce.
NOT_RUN = ("CD-03", "PV-04")


def items(project, check_id):
    return RUNNERS[check_id](project)


def findings(project, check_id):
    return [item for item in items(project, check_id)
            if not item.get("blocked") and not item.get("skipped")]


class CatalogueTest(unittest.TestCase):
    def test_every_check_has_its_ids(self):
        self.assertEqual(len(catalog.CHECKS), 50)
        for check_id, entry in catalog.CHECKS.items():
            self.assertRegex(entry["control"], r"^MASVS-[A-Z]+-\d$", check_id)
            self.assertRegex(entry["maswe"], r"^MASWE-\d{4}$", check_id)
            self.assertRegex(entry["top10"], r"^M\d{1,2}$", check_id)
            self.assertIn(entry["profile"], catalog.PROFILES)
            self.assertIn(entry["group"], catalog.GROUPS)

    def test_every_check_has_a_runner(self):
        self.assertEqual(sorted(RUNNERS), sorted(catalog.CHECKS))

    def test_every_group_has_checks(self):
        for group in catalog.GROUPS:
            self.assertTrue(catalog.group_checks(group), group)

    def test_every_profile_is_used(self):
        used = set(entry["profile"] for entry in catalog.CHECKS.values())
        self.assertEqual(used, set(catalog.PROFILES))


class FiresTest(unittest.TestCase):
    def test_each_check_fires_or_says_it_could_not_run(self):
        for check_id in catalog.CHECKS:
            produced = items(PLANTED, check_id)
            self.assertTrue(produced, "%s produced nothing at all" % check_id)
            if check_id in NOT_RUN:
                self.assertTrue(produced[0].get("blocked") or produced[0].get("skipped"), check_id)
            else:
                self.assertTrue(findings(PLANTED, check_id), "%s did not fire" % check_id)

    def test_no_check_reports_a_finding_on_the_clean_twin(self):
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
        self.assertEqual(critical, {"ST-01", "ST-02", "NW-02", "RS-03", "CR-01"})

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

    def test_absence_findings_stay_low(self):
        for check_id in ("RS-04", "RS-05", "PV-05"):
            for finding in findings(PLANTED, check_id):
                self.assertEqual(finding["severity"], "Low", check_id)


if __name__ == "__main__":
    unittest.main()
