"""Parity with the source skill: the rules are the product, so they are checked verbatim.

Every string in VERBATIM is a rule sentence copied out of
github.com/dietrichgebert/ponytail, skills/ponytail/SKILL.md, after its
frontmatter. If one of them is edited here, the port has drifted and this test
fails with the sentence that drifted.
"""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
DIFFERENCES = SKILL_DIR / "DIFFERENCES.md"
EXAMPLES = SKILL_DIR / "references" / "examples"

VERBATIM = [
    "You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.",
    "Read the task and the code it touches. List every place your change must reach: callers, tests, fixtures, config, exports. Check what your change could break for users: data it would destroy or expose, callers that stop working. That is scope. Extra features are not.",
    "Take the first option that fully works:",
    "1. Does it need to exist? Skip features, options and flexibility nobody asked for, and name them in one line. A vague request (\"build me X\") gets the smallest version that does the core job.",
    "2. Already in this codebase (a helper, component, service, pattern)? Use it the way the surrounding code does.",
    "3. Standard library or a platform feature? Use it, unless the project has its own. A house component beats a native widget.",
    "4. An installed dependency? Use it. Never add a dependency for a few lines.",
    "5. Can it be one line a reader gets at a glance? One line.",
    "6. Otherwise: the minimum code that works.",
    "- Be lazy about the solution, never about the change itself: finish every part the task needs, including the callers, tests and fixtures your change breaks.",
    "- No abstraction, wrapper, type conversion, option, config, boilerplate or \"for later\" code nobody asked for. Keep values in the form the platform already gives you. Deletion beats addition. Keep the structure the codebase already has: its layers, interfaces and conventions.",
    "- The shortest working diff wins, once you know everything it must touch. A one-liner that needs decoding is not short.",
    "- Comment only the why the code cannot show, in one line.",
    "- Bug fix: before you edit, grep every caller of the function you touch, then fix the root cause once in the shared code.",
    "- Code you move or merge keeps its error handling and validation.",
    "- Between options of equal size, take the one that is correct on edge cases.",
    "- Lazy code without its check is unfinished: new non-trivial logic (a branch, a loop, a parser, money or security, or a whole new script or app) leaves one small test or an assert-based self-check. Trivial changes need none.",
    "- A shortcut with a known limit gets a code comment in this form: `shortcut: <the limit>, <when to upgrade>`.",
    "Never cut: validation at trust boundaries, error handling that prevents data loss, security, accessibility, the calibration real hardware needs, anything the user asked for.",
]

TRIGGERS = [
    "any coding task",
    "writing",
    "fixing",
    "refactoring",
    "reviewing",
    "choosing dependencies",
    "lesscode",
    "be lazy",
    "simplest solution",
    "yagni",
    "over-engineering",
    "bloat",
]

LEVELS = [
    "| **lite** | Build what was asked. Name the smaller option in one line and let the user pick. |",
    "| **full** | The rules above. Default. |",
    "| **ultra** | Also question the request: before building, push back on any part the need does not justify. |",
]


def read(path):
    return path.read_text(encoding="utf-8")


class VerbatimRules(unittest.TestCase):
    def test_every_rule_sentence_survives(self):
        skill = read(SKILL)
        for rule in VERBATIM:
            self.assertIn(rule, skill, "rule drifted: " + rule[:60])

    def test_the_shortcut_format_is_exact(self):
        self.assertIn("`shortcut: <the limit>, <when to upgrade>`", read(SKILL))

    def test_the_never_cut_list_is_intact(self):
        skill = read(SKILL)
        for item in ("validation at trust boundaries", "error handling that prevents data loss",
                     "security", "accessibility", "the calibration real hardware needs",
                     "anything the user asked for"):
            self.assertIn(item, skill)


class Wrapper(unittest.TestCase):
    def test_frontmatter(self):
        skill = read(SKILL)
        self.assertTrue(skill.startswith("---\n"))
        front = skill.split("---")[1]
        self.assertIn("name: lesscode", front)
        self.assertIn("license: MIT", front)
        self.assertIn('argument-hint: "[lite|full|ultra|off]"', front)

    def test_every_trigger_condition_is_kept(self):
        front = read(SKILL).split("---")[1].lower()
        for trigger in TRIGGERS:
            self.assertIn(trigger, front, "trigger lost: " + trigger)

    def test_levels_table(self):
        skill = read(SKILL)
        for row in LEVELS:
            self.assertIn(row, skill)

    def test_the_name_is_the_only_thing_rebranded(self):
        skill = read(SKILL)
        self.assertNotIn("ponytail", skill.lower().replace("ponytail/skill.md", ""))

    def test_the_lessons_protocol_points_once(self):
        self.assertEqual(read(SKILL).count("](lessons.md)"), 1)
        self.assertTrue((SKILL_DIR / "lessons.md").is_file())


class Provenance(unittest.TestCase):
    def test_the_licence_travels_with_the_folder(self):
        licence = read(SKILL_DIR / "LICENSE")
        self.assertIn("MIT License", licence)
        self.assertIn("DietrichGebert", licence)

    def test_differences_names_the_source_and_the_licence(self):
        text = read(DIFFERENCES)
        self.assertIn("dietrichgebert/ponytail", text)
        self.assertIn("MIT", text)
        self.assertIn("DietrichGebert", text)

    def test_the_examples_are_present(self):
        files = sorted(p.name for p in EXAMPLES.glob("*.md"))
        self.assertGreaterEqual(len(files), 12, files)

    def test_every_relative_link_resolves(self):
        skill = read(SKILL)
        for target in re.findall(r"\]\(([^)#]+)\)", skill):
            if target.startswith("http"):
                continue
            self.assertTrue((SKILL_DIR / target).resolve().exists(), target)


if __name__ == "__main__":
    unittest.main()
