"""Structural checks: frontmatter, links, routing costs, house rules, and the
two rules this skill must never lose (no mode question, measurement opt-in)."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
REFERENCES = sorted(REF_DIR.glob("*.md"))
MARKDOWN = [SKILL] + REFERENCES
BANNED = ["delve", "leverage", "seamless", "robust", "comprehensive", "holistic",
          "streamline", "empower", "utilize", "groundbreaking", "underscore"]
DASHES = ["\u2014", "\u2013"]
MAX_LINES = 150
COST = re.compile(r"\[([\w.-]+\.md)\]\(references/[\w.-]+\.md\)[^\n]*?\|\s*about ([\d.]+)k")
TOTAL = re.compile(r"all thirteen are about ([\d.]+)k", re.I)
CORE = re.compile(r"core every audit loads: about ([\d.]+)k tokens")
LINK = re.compile(r"\]\(([^)\s]+)\)")


def read(path):
    return path.read_text(encoding="utf-8")


def tokens(path):
    return round(len(read(path).split()) * 4 / 3)


def frontmatter(text):
    if not text.startswith("---\n"):
        raise AssertionError("SKILL.md does not open with a frontmatter block")
    end = text.index("\n---\n", 4)
    fields = {}
    for line in text[4:end].splitlines():
        if line and not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


class FrontmatterTest(unittest.TestCase):
    def test_name_and_description(self):
        fields = frontmatter(read(SKILL))
        self.assertEqual(fields.get("name"), SKILL_DIR.name)
        self.assertGreater(len(fields.get("description", "")), 200)
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertIn("Use when", fields["description"])


class RoutingTest(unittest.TestCase):
    def test_every_relative_link_resolves(self):
        for page in MARKDOWN:
            for target in LINK.findall(read(page)):
                if "://" in target or target.startswith("#"):
                    continue
                path = (page.parent / target.split("#")[0]).resolve()
                self.assertTrue(path.exists(), "%s -> %s" % (page.name, target))

    def test_every_reference_is_reachable_and_says_when(self):
        skill = read(SKILL)
        for page in REFERENCES:
            self.assertIn(page.name, skill, "%s is not linked from SKILL.md" % page.name)
            self.assertTrue(read(page).startswith("# "), page.name)
            self.assertIn("Read this when", read(page), page.name)

    def test_stated_token_costs_match_the_files(self):
        rows = COST.findall(read(SKILL))
        self.assertEqual(len(rows), len(REFERENCES), "every reference needs a cost row")
        for name, stated in rows:
            actual = tokens(REF_DIR / name)
            self.assertLessEqual(abs(float(stated) * 1000 - actual) / actual, 0.20,
                                 "%s is stated as %sk but measures %d tokens" % (name, stated, actual))

    def test_stated_total_matches_the_sum(self):
        stated = float(TOTAL.search(read(SKILL)).group(1)) * 1000
        actual = sum(tokens(page) for page in REFERENCES)
        self.assertLessEqual(abs(stated - actual) / actual, 0.20, "%d vs %d" % (stated, actual))

    def test_stated_core_matches_what_every_audit_loads(self):
        stated = float(CORE.search(read(SKILL)).group(1)) * 1000
        actual = tokens(SKILL) + tokens(REF_DIR / "report.md")
        self.assertLessEqual(abs(stated - actual) / actual, 0.20, "%d vs %d" % (stated, actual))


class HouseRulesTest(unittest.TestCase):
    def test_no_file_over_the_limit(self):
        for page in SKILL_DIR.rglob("*"):
            if page.is_file() and page.suffix in {".md", ".py", ".yaml", ".yml"}:
                lines = read(page).splitlines()
                self.assertLessEqual(len(lines), MAX_LINES, "%s is %d lines" % (page.name, len(lines)))

    def test_no_emdashes_and_no_filler(self):
        for page in MARKDOWN + [SKILL_DIR / "agents" / "openai.yaml"]:
            body = read(page)
            lowered = body.lower()
            for dash in DASHES:
                self.assertNotIn(dash, body, "%s uses a dash this repo does not use" % page.name)
            for word in BANNED:
                self.assertNotIn(word, lowered, "%s uses '%s'" % (page.name, word))

    def test_agent_manifest_is_complete(self):
        manifest = read(SKILL_DIR / "agents" / "openai.yaml")
        for key in ("display_name", "short_description", "default_prompt"):
            self.assertIn(key + ":", manifest)


class StandingRulesTest(unittest.TestCase):
    def test_no_mode_question(self):
        body = read(SKILL).lower()
        self.assertIn("no mode question", body)
        for phrase in ("which mode", "ask the mode", "choose a mode", "mode gate: audit"):
            self.assertNotIn(phrase, body, "SKILL.md reintroduced a mode gate: %s" % phrase)

    def test_it_stays_read_only(self):
        body = read(SKILL)
        for command in ("flutter pub get", "git reset", "git commit", "dart pub upgrade"):
            self.assertIn(command, body)
        self.assertIn("read-only", body.lower())

    def test_measurement_stays_opt_in(self):
        body = read(SKILL)
        self.assertIn("only when he asks", body)
        self.assertIn("DevTools", body)
        self.assertIn("suspected from reading", body)

    def test_it_points_one_page_work_at_page_doctor(self):
        self.assertIn("flutter-page-doctor", read(SKILL))

    def test_the_verdict_vocabulary_is_whole(self):
        body = read(SKILL)
        for verdict in ("PASS WITH NON-BLOCKING ISSUES", "BLOCKED", "FAIL", "RELEASE NOT RECOMMENDED"):
            self.assertIn(verdict, body)

    def test_parallel_audit_is_specified(self):
        body = read(SKILL)
        self.assertIn("Parallel audit", body)
        self.assertIn("split by area, never by folder", body.lower())
        for number in range(1, 6):
            self.assertIn("| %d |" % number, body)


if __name__ == "__main__":
    unittest.main()
