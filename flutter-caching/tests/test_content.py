"""Content checks: every rule this skill promises, and where it lives."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
SNIPPET = re.compile(r"```dart\n(.*?)```", re.S)


def read(path):
    return path.read_text(encoding="utf-8")


class GateTest(unittest.TestCase):
    def test_gate_and_three_verdicts(self):
        skill = read(SKILL)
        self.assertIn("Should this screen be cached at all", skill)
        lowered = skill.lower()
        for verdict in ("cache it", "cache for speed only", "do not cache"):
            self.assertIn(verdict, lowered)
        self.assertIn("Outright no", read(REF_DIR / "decisions.md"))


class MenuTest(unittest.TestCase):
    def test_one_binary_question_opens_the_skill(self):
        skill = read(SKILL)
        self.assertIn("**0. Ask the promise, once.**", skill)
        self.assertIn("Offline, or online for speed?", skill)
        self.assertIn("Skip it when the prompt already answers it", skill)

    def test_no_catalogue_before_the_trace(self):
        skill = read(SKILL)
        self.assertNotIn("Present the menu", skill)
        self.assertIn("recommend only the ones this screen needs", skill)

    def test_all_eight_types_are_listed(self):
        skill = read(SKILL).lower()
        for name in ("offline", "online for speed", "prefetch", "single flight",
                     "negative cache", "pagination", "shared entity", "computed"):
            self.assertIn(name, skill)

    def test_his_pick_comes_before_implementation(self):
        skill = read(SKILL)
        self.assertIn("Implement exactly the picks", skill)
        self.assertIn("He picks one, two or all", skill)
        self.assertIn("types: <the types he picked", read(REF_DIR / "decisions.md"))

    def test_write_queue_is_out_of_scope(self):
        self.assertIn("out of scope", read(SKILL))


class PlatformTest(unittest.TestCase):
    def test_web_never_promises_a_disk_cache(self):
        body = read(REF_DIR / "platforms.md")
        self.assertIn("Never promise a disk cache on web", body)
        self.assertIn("IndexedDB", body)

    def test_web_is_a_three_way_choice_not_a_default(self):
        body = read(REF_DIR / "platforms.md")
        self.assertIn("ask the user which of these three", body)
        for option in ("cached_network_image_ce", "Image.memory", "service worker"):
            self.assertIn(option, body)
        self.assertIn("A recommendation, not a decision", body)
        self.assertIn("record it in the report", body)

    def test_desktop_rule_is_intact(self):
        body = read(REF_DIR / "platforms.md")
        for name in ("path_provider", "getTemporaryDirectory", "getApplicationSupportDirectory",
                     "read-only, or inside the install folder", "fall back to memory"):
            self.assertIn(name, body)


class ExampleTest(unittest.TestCase):
    def test_one_example_and_never_default(self):
        examples = sorted((SKILL_DIR / "examples").glob("*.dart"))
        self.assertEqual(len(examples), 1, "one full screen implementation")
        skill = read(SKILL)
        self.assertIn("examples/orders_cache_screen.dart", skill)
        self.assertIn("opened only then", skill)

    def test_the_example_says_it_is_a_shape(self):
        example = read(SKILL_DIR / "examples" / "orders_cache_screen.dart")
        self.assertIn("shape to copy, not a drop-in", example)


class RuleTest(unittest.TestCase):
    def test_existing_cache_is_checked_first(self):
        self.assertIn("Look for one the project already has", read(SKILL))

    def test_exploration_is_bounded(self):
        self.assertIn("Two rounds of `rg` without a decision", read(SKILL))

    def test_key_carries_user_and_version(self):
        self.assertIn("user id and a schema version", read(SKILL))

    def test_trace_file_is_named(self):
        self.assertIn(".agent/caching/", read(SKILL))
        self.assertIn(".gitignore", read(REF_DIR / "decisions.md"))

    def test_self_check_and_sign_out(self):
        self.assertIn("Close the self-check", read(SKILL))
        decisions = read(REF_DIR / "decisions.md")
        for item in ("tests pass", "offline check", "No second cache", "## Sign-out contract"):
            self.assertIn(item, decisions)

    def test_migration_path_exists(self):
        decisions = read(REF_DIR / "decisions.md")
        self.assertIn("## Changing a cache that already exists", decisions)
        self.assertIn("Never two writers on one key", decisions)
        self.assertIn("bump the key's version", decisions)
        self.assertIn("the migration path there", read(SKILL))

    def test_debug_line_is_debug_only(self):
        body = read(REF_DIR / "strategies.md")
        self.assertIn("kDebugMode", body)
        self.assertIn("release ships no noise", body)

    def test_ttl_tests_do_not_sleep(self):
        body = read(REF_DIR / "strategies.md")
        self.assertIn("TTL tests never sleep", body)
        self.assertIn("fake_async", body)

    def test_report_template_is_bounded(self):
        decisions = read(REF_DIR / "decisions.md")
        block = decisions.split("## Report")[1].split("```")[1]
        self.assertLessEqual(len(block.strip().splitlines()), 15)


class SnippetTest(unittest.TestCase):
    def test_one_short_snippet_per_reference(self):
        for page in sorted(REF_DIR.glob("*.md")):
            blocks = SNIPPET.findall(read(page))
            self.assertLessEqual(len(blocks), 1, "%s has %d dart snippets" % (page.name, len(blocks)))
            for block in blocks:
                self.assertLessEqual(len(block.splitlines()), 18, page.name)


if __name__ == "__main__":
    unittest.main()
