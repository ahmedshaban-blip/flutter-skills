"""The three tool adapters, stubbed so they are tested with none of them installed."""

import json
import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import runners  # noqa: E402
import tool_apkleaks  # noqa: E402
import tool_gitleaks  # noqa: E402
import tool_semgrep  # noqa: E402
from project import Project  # noqa: E402

PLANTED = Project(SKILL_DIR / "tests" / "fixtures" / "planted")
CLEAN = Project(SKILL_DIR / "tests" / "fixtures" / "clean")


class GitleaksTest(unittest.TestCase):
    def test_absent_tool_returns_nothing(self):
        original = tool_gitleaks.shutil.which
        tool_gitleaks.shutil.which = lambda name: None
        try:
            self.assertEqual(tool_gitleaks.findings(PLANTED), [])
        finally:
            tool_gitleaks.shutil.which = original

    def test_a_leak_becomes_a_suspected_finding_without_the_value(self):
        class Done(object):
            stdout = json.dumps([{"RuleID": "generic-api-key", "File": "lib/core/api.dart",
                                  "StartLine": 5, "Secret": "never-stored"}])
            stderr = ""

        originals = (tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run)
        tool_gitleaks.shutil.which = lambda name: "/usr/bin/gitleaks"
        tool_gitleaks.subprocess.run = lambda *a, **k: Done()
        try:
            found = tool_gitleaks.findings(PLANTED)
        finally:
            tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run = originals
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["confidence"], "suspected")
        self.assertNotIn("never-stored", json.dumps(found))

    def test_bad_json_returns_nothing(self):
        class Done(object):
            stdout = "not json"
            stderr = ""

        originals = (tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run)
        tool_gitleaks.shutil.which = lambda name: "/usr/bin/gitleaks"
        tool_gitleaks.subprocess.run = lambda *a, **k: Done()
        try:
            self.assertEqual(tool_gitleaks.findings(PLANTED), [])
        finally:
            tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run = originals


class OtherToolsTest(unittest.TestCase):
    def test_apkleaks_without_an_artifact_returns_nothing(self):
        self.assertEqual(tool_apkleaks.findings(PLANTED), [])

    def test_apkleaks_without_the_tool_returns_nothing(self):
        project = Project(SKILL_DIR / "tests" / "fixtures" / "clean")
        project.artifact = "some.apk"
        original = tool_apkleaks.shutil.which
        tool_apkleaks.shutil.which = lambda name: None
        try:
            self.assertEqual(tool_apkleaks.findings(project), [])
        finally:
            tool_apkleaks.shutil.which = original

    def test_semgrep_without_the_tool_returns_nothing(self):
        original = tool_semgrep.shutil.which
        tool_semgrep.shutil.which = lambda name: None
        try:
            self.assertEqual(tool_semgrep.findings(PLANTED), [])
        finally:
            tool_semgrep.shutil.which = original

    def test_the_semgrep_rules_file_exists_and_names_its_checks(self):
        self.assertTrue(tool_semgrep.RULES.exists())
        text = tool_semgrep.RULES.read_text(encoding="utf-8")
        for rule in tool_semgrep.BY_RULE:
            self.assertIn(rule, text)


class PipelineTest(unittest.TestCase):
    def test_a_tool_finding_joins_its_check(self):
        import runners

        class Done(object):
            stdout = json.dumps([{"RuleID": "generic-api-key", "File": "lib/core/api.dart", "StartLine": 5}])
            stderr = ""

        originals = (tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run)
        tool_gitleaks.shutil.which = lambda name: "/usr/bin/gitleaks"
        tool_gitleaks.subprocess.run = lambda *a, **k: Done()
        try:
            results = runners.run_all(CLEAN, ["MAS-L1"])
        finally:
            tool_gitleaks.shutil.which, tool_gitleaks.subprocess.run = originals
        checks = [item["check"] for item in results.get("ST-01", [])]
        self.assertIn("ST-01", checks)


if __name__ == "__main__":
    unittest.main()
