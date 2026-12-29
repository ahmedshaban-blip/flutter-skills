"""Structural checks: frontmatter, links, routing costs, house rules, and the
three rules this skill exists for."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
MARKDOWN = [SKILL] + sorted(REF_DIR.glob("*.md"))

BANNED = ["delve", "leverage", "seamless", "robust", "comprehensive", "holistic",
          "streamline", "empower", "utilize", "groundbreaking", "underscore", "crucial"]
DASHES = ["\u2014", "\u2013"]
MAX_LINES = 150
COST = re.compile(r"\[([\w.-]+\.md)\]\(references/[\w.-]+\.md\)[^\n]*?\|\s*about ([\d.]+)k")
CORE = re.compile(r"Core every audit loads: about ([\d.]+)k")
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
    def test_name_is_security_audit(self):
        self.assertEqual(frontmatter(read(SKILL)).get("name"), "SecurityAudit")

    def test_description_length_and_use_when(self):
        description = frontmatter(read(SKILL))["description"]
        self.assertGreater(len(description), 200)
        self.assertLessEqual(len(description), 1024)
        self.assertIn("Use when", description)

    def test_first_line_after_frontmatter_is_the_name(self):
        body = read(SKILL).split("\n---\n", 1)[1].strip().splitlines()
        self.assertEqual(body[0], "# SecurityAudit")


class HouseRulesTest(unittest.TestCase):
    def test_no_file_outgrows_the_limit(self):
        for path in MARKDOWN:
            self.assertLessEqual(len(read(path).splitlines()), MAX_LINES, path.name)

    def test_no_em_or_en_dashes(self):
        for path in MARKDOWN:
            text = read(path)
            for dash in DASHES:
                self.assertNotIn(dash, text, path.name)

    def test_no_banned_words(self):
        for path in MARKDOWN:
            lowered = read(path).lower()
            for word in BANNED:
                self.assertNotIn(word, lowered, "%s in %s" % (word, path.name))

    def test_every_link_resolves(self):
        for path in MARKDOWN:
            for target in LINK.findall(read(path)):
                if target.startswith("http"):
                    continue
                resolved = (path.parent / target).resolve()
                self.assertTrue(resolved.exists(), "%s -> %s" % (path.name, target))


class RoutingCostTest(unittest.TestCase):
    def test_each_reference_is_routed_with_its_cost(self):
        routed = dict((name, float(cost)) for name, cost in COST.findall(read(SKILL)))
        self.assertEqual(sorted(routed), sorted(p.name for p in REF_DIR.glob("*.md")))
        for name, stated in routed.items():
            actual = tokens(REF_DIR / name) / 1000.0
            self.assertLess(abs(actual - stated), 0.1, "%s says %sk, is %.2fk" % (name, stated, actual))

    def test_core_cost_matches_the_file(self):
        stated = float(CORE.search(read(SKILL)).group(1))
        actual = tokens(SKILL) / 1000.0
        self.assertLess(abs(actual - stated), 0.1, "core says %sk, is %.2fk" % (stated, actual))


class RuleTest(unittest.TestCase):
    def test_the_three_rules_are_in_the_skill(self):
        text = read(SKILL)
        for phrase in ("Accuracy over coverage", "The scanner finds, the agent judges", "Token budget"):
            self.assertIn(phrase, text)

    def test_accuracy_language_is_explicit(self):
        text = read(SKILL)
        self.assertIn("suspected", text)
        self.assertIn("blocked", text)
        self.assertIn("never `pass`", text)
        self.assertIn("No finding without a verified evidence line", text)

    def test_token_budget_states_numbers_and_the_read_limit(self):
        text = read(SKILL)
        self.assertIn("about 0.15k tokens per finding", text)
        self.assertIn("ten before and ten after", text)
        self.assertIn("At most two references in one run", text)

    def test_logic_is_never_changed(self):
        self.assertIn("No app logic, ever", read(SKILL))

    def test_the_catalogue_is_stated_as_complete_and_bounded(self):
        text = read(SKILL)
        self.assertIn("50 checks", text)
        self.assertIn("It is still a reading of the project", text)
