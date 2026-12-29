"""Audit mode: the gate points at it, every case is there, per platform."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
AUDIT = SKILL_DIR / "references" / "audit.md"

GROUPS = [
    ("F", 4), ("P", 4), ("T", 4), ("R", 3), ("X", 6), ("S", 5),
    ("C", 5), ("V", 6), ("D", 4), ("N", 3), ("Y", 4), ("W", 6),
]
PLATFORMS = {"all", "android", "ios", "android, ios", "web"}


def read(path):
    return path.read_text(encoding="utf-8")


def rows():
    return re.findall(r"^\| ([A-Z]\d) \| ([a-z, ]+) \| (.+?) \| (.+?) \|$", read(AUDIT), re.M)


class GateTest(unittest.TestCase):
    def test_the_gate_points_at_the_audit_cases(self):
        skill = read(SKILL)
        self.assertTrue("references/audit.md" in skill)
        self.assertTrue("It **never edits code**" in skill)

    def test_the_gate_names_all_three_scopes(self):
        self.assertTrue("one named screen, several screens, or every screen" in read(SKILL))


class CaseTest(unittest.TestCase):
    def test_every_group_and_case_is_present(self):
        body = read(AUDIT)
        for prefix, count in GROUPS:
            for number in range(1, count + 1):
                self.assertTrue("| %s%d |" % (prefix, number) in body, "%s%d is missing" % (prefix, number))

    def test_no_case_id_is_repeated(self):
        ids = [row[0] for row in rows()]
        self.assertEqual(len(ids), sum(count for _, count in GROUPS))
        self.assertEqual(len(ids), len(set(ids)), "a case id is repeated")

    def test_the_twelve_groups_are_there(self):
        heads = re.findall(r"^### \d+\. (.+)$", read(AUDIT), re.M)
        self.assertEqual(len(heads), 12)
        for name in ("Formats", "Placement", "Timing", "Rewarded", "Failure",
                     "State and memory", "Privacy and consent",
                     "Configuration and versions", "Development safety",
                     "Networks", "Policy", "Web"):
            self.assertTrue(name in heads, "missing group: %s" % name)

    def test_every_format_is_listed(self):
        body = read(AUDIT)
        for fmt in ("banner", "interstitial", "rewarded interstitial", "native", "app open"):
            self.assertTrue(fmt in body, "missing format: %s" % fmt)


class PlatformTest(unittest.TestCase):
    def test_every_case_names_its_platforms(self):
        for cid, platform, _, _ in rows():
            self.assertTrue(platform in PLATFORMS, "%s has platform '%s'" % (cid, platform))

    def test_ios_cases_are_ios(self):
        found = {cid: platform for cid, platform, _, _ in rows()}
        for cid in ("C1", "C5", "V4"):
            self.assertEqual(found[cid], "ios", cid)

    def test_android_cases_are_android(self):
        found = {cid: platform for cid, platform, _, _ in rows()}
        for cid in ("V5", "V6", "Y2"):
            self.assertEqual(found[cid], "android", cid)

    def test_the_web_cases_are_web(self):
        found = {cid: platform for cid, platform, _, _ in rows()}
        for number in range(1, 7):
            self.assertEqual(found["W%d" % number], "web", "W%d" % number)

    def test_a_missing_platform_is_not_a_failure(self):
        body = read(AUDIT)
        self.assertTrue("not run on a web project" in body)
        self.assertTrue("does not report those as failures" in body)

    def test_ad_id_is_an_android_case(self):
        row = [r for r in rows() if r[0] == "V6"][0]
        self.assertTrue("advertising ID permission" in row[3])


class VersionCaseTest(unittest.TestCase):
    def test_v2_classifies_instead_of_comparing(self):
        row = [r for r in rows() if r[0] == "V2"][0]
        self.assertTrue("classified as material or routine" in row[3])

    def test_it_is_not_about_admob_only(self):
        body = read(AUDIT)
        self.assertTrue("not about AdMob only" in body)
        self.assertTrue("whatever network the project uses" in body.lower())

    def test_the_two_classes_are_defined(self):
        body = read(AUDIT)
        self.assertTrue("**Material**: a breaking API change" in body)
        self.assertTrue("**Routine**: no material effect" in body)

    def test_a_bare_newer_version_is_not_a_choice(self):
        self.assertTrue("is not an acceptable choice" in read(AUDIT))

    def test_the_user_decides_and_the_audit_never_updates(self):
        body = read(AUDIT)
        self.assertTrue("The decision is always his" in body)
        self.assertTrue("never performs an update on its own" in body)


class ReportTest(unittest.TestCase):
    def test_a_line_has_the_four_parts(self):
        body = read(AUDIT)
        for part in ("PASS", "PROBLEM", "severity", "file:line"):
            self.assertTrue(part in body, "the report is missing: %s" % part)

    def test_severity_is_defined(self):
        body = read(AUDIT)
        for word in ("**Critical**", "**High**", "**Medium**", "**Low**"):
            self.assertTrue(word in body, "severity is missing: %s" % word)

    def test_it_asks_before_fixing(self):
        body = read(AUDIT).lower()
        self.assertTrue("fix these now?" in body)
        self.assertTrue("never edits code" in body)
        self.assertTrue("it does not fix, refactor, reformat" in body)

    def test_it_does_not_guess_without_a_device(self):
        body = read(AUDIT)
        self.assertTrue("not run, needs a device" in body)
        self.assertTrue("not run, needs a browser" in body)

    def test_an_empty_project_is_not_audited(self):
        self.assertTrue("no ad code, say so and stop" in read(AUDIT))


if __name__ == "__main__":
    unittest.main()
