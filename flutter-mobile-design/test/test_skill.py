"""Structural checks for the flutter-mobile-design skill: the frontmatter, the
lesson pointer, the routing to every reference, the house rules, and the parts of
the team pipeline the skill exists for."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
REFERENCES = sorted(REF_DIR.glob("*.md"))
MARKDOWN = [SKILL] + REFERENCES
MAX_LINES = 150
POINTER = ("Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. "
           "Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).")
BANNED = [
    "delve", "leverage", "seamless", "robust", "comprehensive", "holistic",
    "streamline", "empower", "utilize", "groundbreaking", "underscore",
]
DASHES = ["\u2014", "\u2013"]
LINK = re.compile(r"\]\(([^)\s]+)\)")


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
    def test_name_and_description(self):
        fields = frontmatter(read(SKILL))
        self.assertEqual(fields.get("name"), SKILL_DIR.name)
        self.assertGreater(len(fields.get("description", "")), 200)
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertIn("Use when", fields["description"])


class SizeTest(unittest.TestCase):
    def test_every_hand_written_page_is_under_the_cap(self):
        for page in MARKDOWN:
            count = len(read(page).splitlines())
            self.assertLessEqual(count, MAX_LINES, "%s is %d lines" % (page.name, count))


class LessonPointerTest(unittest.TestCase):
    def test_pointer_is_line_seven_and_appears_once(self):
        lines = read(SKILL).splitlines()
        self.assertEqual(lines[6], POINTER)
        self.assertEqual(read(SKILL).count("lessons.local.md"), 2)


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


class HouseRulesTest(unittest.TestCase):
    def test_no_em_or_en_dashes(self):
        for page in MARKDOWN:
            for dash in DASHES:
                self.assertNotIn(dash, read(page), page.name)

    def test_no_inflated_vocabulary(self):
        for page in MARKDOWN:
            body = read(page).lower()
            for word in BANNED:
                self.assertNotIn(word, body, "%s uses %r" % (page.name, word))


class TeamTest(unittest.TestCase):
    def test_the_six_roles_are_named_in_order(self):
        team = read(REF_DIR / "team.md")
        roles = ["Design Lead", "UX / IA", "UI Designer", "Motion Designer",
                 "Accessibility", "Flutter Lead"]
        positions = [team.find("## %d. %s" % (i + 1, role)) for i, role in enumerate(roles)]
        self.assertNotIn(-1, positions, positions)
        self.assertEqual(positions, sorted(positions))

    def test_skill_routes_motion_through_the_motion_skill(self):
        skill = read(SKILL)
        self.assertIn("flutter-motion-design", skill)
        self.assertIn("if that skill is not installed", skill)

    def test_the_preview_page_comes_before_the_dart(self):
        skill = read(SKILL)
        self.assertIn("Do not write motion Dart before the user has watched the page", skill)
        self.assertIn("mp build motion-spec.json -o motion-preview.html", skill)


class StandardsTest(unittest.TestCase):
    def test_fourteen_standards_numbered_without_gaps(self):
        standards = read(REF_DIR / "standards.md")
        numbers = [int(n) for n in re.findall(r"^## (\d+)\. ", standards, re.M)]
        self.assertEqual(numbers, list(range(1, 15)))

    def test_each_standard_states_a_pass_condition(self):
        standards = read(REF_DIR / "standards.md")
        self.assertEqual(standards.count("**Pass:**"), 14)


class GatesTest(unittest.TestCase):
    def test_all_five_gates_are_defined(self):
        gates = read(REF_DIR / "gates.md")
        for n in range(5):
            self.assertIn("## Gate %d" % n, gates)
        for needle in ("flutter_screenutil", "MediaQuery", "pubspec.yaml",
                       "lib/core/theming", "skeleton stays in sync"):
            self.assertIn(needle, gates)


class AntiSlopTest(unittest.TestCase):
    def test_the_banned_list_is_stated(self):
        page = read(REF_DIR / "anti-slop.md")
        for needle in ("terracotta", "neon green", "purple", "inter as the default font", "glassmorphism",
                       "eyebrow", "monospace", "lorem", "gradient", "emoji"):
            self.assertIn(needle, page.lower(), needle)

    def test_findings_carry_one_of_the_two_labels(self):
        page = read(REF_DIR / "anti-slop.md")
        self.assertIn("confirmed from the code", page)
        self.assertIn("likely from reading", page)

    def test_the_three_checks_are_named(self):
        page = read(REF_DIR / "anti-slop.md")
        for needle in ("Automated scan of the code", "Visual check on a screenshot",
                       "Review against the brief"):
            self.assertIn(needle, page)


class CouncilTest(unittest.TestCase):
    def test_five_members_each_pass_or_fail_with_one_reason(self):
        council = read(REF_DIR / "council.md")
        members = ["Design Critic", "UX Critic", "Accessibility Auditor",
                   "Flutter Auditor", "Design Lead"]
        positions = [council.find("## %d. %s" % (i + 1, name)) for i, name in enumerate(members)]
        self.assertNotIn(-1, positions, positions)
        self.assertEqual(positions, sorted(positions))
        self.assertIn("No delivery before all five pass", council)
        self.assertIn("one reason only", council)


class RemovedRulesTest(unittest.TestCase):
    def test_the_mandatory_element_removal_rule_is_gone(self):
        self.assertNotIn("remove one unnecessary", read(SKILL).lower())

    def test_the_copy_section_is_conditional(self):
        skill = read(SKILL)
        self.assertIn("## Copy, when there is copy", skill)
        self.assertIn("skips this section", skill)


class EditPathTest(unittest.TestCase):
    def test_the_edit_path_runs_roles_on_the_delta(self):
        team = read(REF_DIR / "team.md")
        self.assertIn("## On an edit to an existing screen", team)
        for role in ("Design Lead", "UX / IA", "UI Designer", "Motion Designer",
                     "Accessibility", "Flutter Lead"):
            self.assertIn("| %s |" % role, team, role)
        self.assertIn("when the change touches the visual system", team)
        self.assertIn("when the change involves motion", team)

    def test_gate_four_names_the_delta_and_the_council(self):
        gates = read(REF_DIR / "gates.md")
        self.assertIn("The roles run on the delta", gates)
        self.assertIn("all five members", gates)


class CouncilEditTest(unittest.TestCase):
    def test_all_five_review_an_edit(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("All five members review every edit", council)
        self.assertIn("did the edit break the concept", council)

    def test_skeleton_sync_blocks_two_members(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("blocking item for two members", council)
        self.assertIn("UX Critic and the Flutter Auditor", council)


class RoundsTest(unittest.TestCase):
    def test_two_rounds_then_escalation(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("Two rounds per failing item", council)
        self.assertIn("escalates to the user", council)
        self.assertIn("the Design Lead decides", council)
        self.assertIn("No delivery with an open fail", council)
        self.assertIn("verdicts are written into", council)


class FontTest(unittest.TestCase):
    def test_the_project_font_is_the_only_font(self):
        preview = read(REF_DIR / "preview.md")
        self.assertIn("the project's font", preview)
        self.assertIn("No other font is ever named", preview)
        self.assertIn("Cairo", preview)
        self.assertIn("fallback", preview)

    def test_no_outside_font_in_the_example_spec(self):
        self.assertNotIn('"family": "Cairo"', read(REF_DIR / "preview.md"))

    def test_the_typography_standard_states_the_rule(self):
        self.assertIn("Cairo is the default", read(REF_DIR / "standards.md"))


class HillclimbTest(unittest.TestCase):
    def test_the_optional_stage_is_defined(self):
        page = read(REF_DIR / "hillclimb.md")
        self.assertIn("flutter-hillclimb", page)
        self.assertIn("adb", page)
        self.assertIn("Default 3", page)
        self.assertIn("proposal, never an execution", page)
        self.assertIn("council's weakest item", page)

    def test_the_skill_offers_it_after_the_council(self):
        skill = read(SKILL)
        self.assertIn("## After the council: the optional hillclimb", skill)
        self.assertIn("hillclimb.md", skill)

class CaptureTest(unittest.TestCase):
    """Capture is mandatory before the council, and it is the council's input."""

    def test_the_rule_is_stated(self):
        text = read(SKILL) + read(REF_DIR / "capture.md")
        self.assertIn("No capture, no council", text)
        self.assertIn("The council never votes blind", text)

    def test_the_one_question_has_numbered_options_and_a_default(self):
        page = read(REF_DIR / "capture.md")
        for needle in ("1. Golden tests in CI", "2. A real device", "3. Both",
                       "the default", "VM Service URI"):
            self.assertIn(needle, page, needle)

    def test_the_matrix_and_the_font_rule(self):
        page = read(REF_DIR / "capture.md")
        for needle in ("360 x 800", "412 x 915", "768 x 1024", "light, dark", "en, ar",
                       "Pin the font", "flutter_test_config.dart", "matchesGoldenFile"):
            self.assertIn(needle, page, needle)

    def test_the_device_route_falls_back_only_with_agreement(self):
        page = read(REF_DIR / "capture.md")
        self.assertIn("only with his agreement", page)
        self.assertIn("adb", page)

    def test_the_council_sits_on_the_capture(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("No capture, no council", council)
        self.assertIn("capture.md", council)

    def test_the_pipeline_captures_before_it_votes(self):
        skill = read(SKILL)
        self.assertIn("| 7 | Capture |", skill)
        self.assertIn("| 8 | Council |", skill)


class AuditLayerTest(unittest.TestCase):
    """The Flutter audit layer: the scan, the token audit, the semantics and state
    tests, the report, and the fixtures that calibrate it."""

    def test_the_references_and_the_script_exist(self):
        for name in ("capture.md", "audit.md"):
            self.assertTrue((REF_DIR / name).exists(), name)
        self.assertTrue((SKILL_DIR / "scripts" / "design_audit.py").exists())
        for fixture in ("slop", "clean", "borderline"):
            base = SKILL_DIR / "assets" / "fixtures" / fixture
            self.assertTrue((base / "screen.dart").exists(), fixture)

    def test_the_audit_states_its_five_parts(self):
        page = read(REF_DIR / "audit.md")
        for n in range(1, 6):
            self.assertIn("## %d. " % n, page)
        for needle in ("Semantics", "48 by 48", "heading order", "colour alone",
                       "widget test per state", "flutter-design-audit/1"):
            self.assertIn(needle, page, needle)

    def test_the_report_is_named_in_the_skill(self):
        skill = read(SKILL)
        self.assertIn("scripts/design_audit.py", skill)
        self.assertIn(".audit/report.json", skill)

    def test_a_skipped_check_is_never_a_pass(self):
        self.assertIn("never as passed", read(SKILL) + read(REF_DIR / "audit.md"))

class RecaptureTest(unittest.TestCase):
    """A fix is re-captured before it can pass, scoped, on the same route."""

    def test_the_council_does_not_edit(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("The council does not edit", council)
        self.assertIn("the role that owns the fix", council)

    def test_a_visual_fail_needs_a_crop(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("A visual fail carries a screenshot crop", council)
        self.assertIn("A visual fail with no crop is not a fail", council)

    def test_the_recapture_is_scoped_and_on_the_same_route(self):
        text = read(REF_DIR / "council.md") + read(REF_DIR / "capture.md")
        self.assertIn("scoped to the cells the change touched", text)
        self.assertIn("same route", text)
        self.assertIn("not the whole matrix", text)

    def test_a_global_token_widens_it(self):
        text = read(REF_DIR / "council.md") + read(REF_DIR / "capture.md")
        self.assertIn("global token", text)
        self.assertIn("widens to every cell that uses that token", text)

    def test_no_visual_pass_without_a_post_fix_capture(self):
        text = read(REF_DIR / "council.md") + read(SKILL)
        self.assertIn("No pass on a visual item without a post-fix capture", text)

    def test_the_same_member_reviews_and_the_rounds_are_capped(self):
        council = read(REF_DIR / "council.md")
        self.assertIn("The same member who failed the item re-reviews that item", council)
        self.assertIn("Two rounds per item", council)
        self.assertIn("escalates to the user", council)


if __name__ == "__main__":
    unittest.main()
