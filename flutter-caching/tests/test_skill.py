"""Structural checks for the flutter-caching skill.

Nothing here judges the advice. It checks the things a reader would otherwise
find broken later: frontmatter, links that point at files that exist, a
reference nobody routes to, a file that grew past the house limit, and the
words this repo does not use.
"""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REFERENCE_DIR = SKILL_DIR / "references"
REFERENCES = sorted(REFERENCE_DIR.glob("*.md"))
MARKDOWN = [SKILL] + REFERENCES
BANNED = [
    "delve", "leverage", "seamless", "robust", "comprehensive", "holistic",
    "streamline", "empower", "utilize", "groundbreaking", "underscore",
]
DASHES = ["\u2014", "\u2013"]
MAX_LINES = 150


def read(path):
    return path.read_text(encoding="utf-8")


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
    def test_name_matches_folder(self):
        self.assertEqual(frontmatter(read(SKILL)).get("name"), SKILL_DIR.name)

    def test_description_is_present_and_bounded(self):
        description = frontmatter(read(SKILL)).get("description", "")
        self.assertGreater(len(description), 200)
        self.assertLessEqual(len(description), 1024)

    def test_description_says_when_to_use_it(self):
        self.assertIn("Use when", frontmatter(read(SKILL))["description"])


class LinksTest(unittest.TestCase):
    def test_every_relative_link_resolves(self):
        pattern = re.compile(r"\]\(([^)\s]+)\)")
        for page in MARKDOWN:
            for target in pattern.findall(read(page)):
                if "://" in target or target.startswith("#"):
                    continue
                resolved = (page.parent / target.split("#")[0]).resolve()
                self.assertTrue(resolved.exists(), "%s -> %s" % (page.name, target))

    def test_every_reference_is_reachable_from_skill(self):
        text = read(SKILL)
        for page in REFERENCES:
            self.assertIn(page.name, text, "%s is not linked from SKILL.md" % page.name)

    def test_every_reference_says_when_to_read_it(self):
        for page in REFERENCES:
            body = read(page)
            self.assertTrue(body.startswith("# "), page.name)
            self.assertIn("Read this when", body, page.name)


class HouseRulesTest(unittest.TestCase):
    def test_no_file_over_the_limit(self):
        for page in SKILL_DIR.rglob("*"):
            if page.is_file() and page.suffix in {".md", ".py", ".yaml", ".yml"}:
                lines = read(page).splitlines()
                self.assertLessEqual(len(lines), MAX_LINES, "%s is %d lines" % (page.name, len(lines)))

    def test_no_emdashes(self):
        for page in MARKDOWN:
            body = read(page)
            for dash in DASHES:
                self.assertNotIn(dash, body, "%s uses a dash this repo does not use" % page.name)

    def test_no_banned_words(self):
        for page in MARKDOWN + [SKILL_DIR / "agents" / "openai.yaml"]:
            lowered = read(page).lower()
            for word in BANNED:
                self.assertNotIn(word, lowered, "%s uses '%s'" % (page.name, word))

    def test_no_size_numbers(self):
        pattern = re.compile(r"\d+\s*(mb|mib|kb|kib|gb|gib|px|percent)\b|\d+\s*%", re.I)
        for page in MARKDOWN:
            for line in read(page).splitlines():
                self.assertIsNone(
                    pattern.search(line), "%s states a size: %s" % (page.name, line[:90])
                )

    def test_agent_manifest_is_complete(self):
        manifest = read(SKILL_DIR / "agents" / "openai.yaml")
        for key in ("display_name", "short_description", "default_prompt"):
            self.assertIn(key + ":", manifest)

class GateTest(unittest.TestCase):
    def test_gate_is_in_skill_and_routes_to_strategies(self):
        skill = read(SKILL)
        self.assertIn("Should this screen be cached at all", skill)
        self.assertIn("references/strategies.md", skill)

    def test_the_three_verdicts_are_named(self):
        skill = read(SKILL).lower()
        for verdict in ("cache it", "cache for speed only", "do not cache"):
            self.assertIn(verdict, skill)

    def test_strategies_carries_the_reasoning(self):
        body = read(REFERENCE_DIR / "strategies.md")
        self.assertIn("Should this screen be cached at all", body)
        self.assertIn("Outright no", body)


if __name__ == "__main__":
    unittest.main()
