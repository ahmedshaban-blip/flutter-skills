"""Every cause of an ad that does not show: the reference, and the code that prevents it."""

import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
REFS = [SKILL_DIR / "references" / "no-show.md",
        SKILL_DIR / "references" / "no-show-networks.md"]
PREFLIGHT = SKILL_DIR / "scripts" / "preflight.py"
EXAMPLES = SKILL_DIR / "examples"

HIS_IDS = (["A%d" % n for n in range(1, 12)] + ["B%d" % n for n in range(1, 15)]
           + ["C%d" % n for n in range(1, 7)] + ["D%d" % n for n in range(1, 7)]
           + ["E%d" % n for n in range(1, 8)] + ["F%d" % n for n in range(1, 5)]
           + ["G%d" % n for n in range(1, 5)])
NET_IDS = ["F%d" % n for n in range(1, 7)] + ["G%d" % n for n in range(1, 8)] + \
          ["H%d" % n for n in range(1, 8)]
ROW = re.compile(r"^\| ([A-H]\d{1,2}[a-z]?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", re.M)
SOURCE = re.compile(r"^- S(\d+) `(https://[^`]+)`", re.M)


def read(path):
    return path.read_text(encoding="utf-8")


def example(name):
    return read(EXAMPLES / name)


def rows():
    return [row for page in REFS for row in ROW.findall(read(page))]


class ReferenceTest(unittest.TestCase):
    def test_every_cause_in_his_notes_has_a_row(self):
        found = {row[0] for row in rows()}
        for cid in HIS_IDS:
            self.assertIn(cid, found, "no row for %s" % cid)

    def test_every_row_names_its_source(self):
        for cid, _cause, _log, _code, _check, source in rows():
            self.assertRegex(source, r"^S\d+", "row %s has no source" % cid)

    def test_the_network_file_covers_its_routes(self):
        found = {row[0] for row in rows()}
        for cid in NET_IDS:
            self.assertIn(cid, found, "no row for %s" % cid)

    def test_every_cited_source_has_a_page(self):
        pages = {m.group(1) for page in REFS for m in SOURCE.finditer(read(page))}
        self.assertGreaterEqual(len(pages), 15)
        for row in rows():
            for source in row[5].split(","):
                number = source.strip().replace("S", "")
                if number == "10":  # his own field notes, a file, not a page
                    continue
                self.assertIn(number, pages,
                              "row %s cites a source with no URL" % row[0])
        self.assertIn("S10 his own field notes", read(REFS[0]))

    def test_the_golden_rule_and_the_diagnosis_table_are_there(self):
        body = read(REFS[0])
        self.assertIn("if test ads render, the integration is sound", body)
        self.assertIn("## The quick diagnosis", body)
        for symptom in ("No log line at all", "No fill", "Loaded, but nothing visible",
                        "Shows once, then never", "The reward never arrives"):
            self.assertIn(symptom, body, "the diagnosis table is missing: %s" % symptom)

    def test_it_covers_both_modes_and_the_preflight(self):
        body = read(REFS[0])
        self.assertIn("integration mode before the walkthrough", body)
        self.assertIn("in audit mode before the report", body)
        self.assertIn("scripts/preflight.py", body)
        self.assertIn("never an edit", body)


    def test_every_check_the_preflight_prints_has_a_row(self):
        printed = set(re.findall(r'"([A-H]\d{1,2}[a-z]?)"', read(PREFLIGHT)))
        found = {row[0] for row in rows()}
        for cid in printed:
            self.assertIn(cid, found, "the pre-flight prints %s with no row" % cid)


class PreventionInCodeTest(unittest.TestCase):
    def test_the_request_is_held_and_replayed(self):
        gate = example("ad_gate.dart")
        for phrase in ("Future<bool> waitUntilReady", "void hold(", "void allow()",
                       "for (final request in held)", "void shutFor("):
            self.assertIn(phrase, gate, "ad_gate.dart is missing: %s" % phrase)
        core = example("ad_core.dart")
        self.assertIn("gate.hold(() => load(format, placement));", core)
        self.assertIn("_sync(); // opens the gate and replays every held request", core)

    def test_a_blocked_request_says_why(self):
        gate = example("ad_gate.dart")
        self.assertIn("String get reason", gate)
        self.assertIn("debugPrint('[ads] requests held: $reason')", gate)
        for reason in ("consent has not allowed ad requests yet", "the ad-free tier is on",
                       "the SDK is not initialized yet"):
            self.assertIn(reason, gate, "the gate does not name: %s" % reason)

    def test_the_slot_rebuilds_and_has_a_floor(self):
        slot = example("ad_slot.dart")
        self.assertIn("ValueListenableBuilder<int>", slot)
        self.assertIn("minHeight: height ?? kAdMinBoxHeight", slot)
        self.assertIn("const double kAdMinBoxHeight = 50;", example("ad_types.dart"))

    def test_a_single_use_ad_reloads_after_it_closes(self):
        core = example("ad_core.dart")
        show = core[core.index("Future<bool> show("):core.index("void scheduleRetry")]
        self.assertIn("await handle.show(onReward: onReward)", show)
        self.assertIn("if (format != AdFormat.banner && format != AdFormat.native)", show)
        self.assertIn("await load(format, placement);", show)

    def test_is_ready_is_checked_before_the_show(self):
        core = example("ad_core.dart")
        show = core[core.index("Future<bool> show("):core.index("void scheduleRetry")]
        self.assertLess(show.index("!handle.isReady"), show.index("handle.show("))

    def test_dispose_cancels_the_retries(self):
        core = example("ad_core.dart")
        body = core[core.index("void disposeAll()"):]
        self.assertIn("timer.cancel()", body)
        self.assertIn("handle.dispose()", body)

    def test_test_ids_never_reach_release(self):
        mob = example("mobile_ads.dart")
        self.assertIn("kDebugMode ? _testIds[format] : null", mob)
        self.assertIn("throw StateError", mob)
        for page in sorted(EXAMPLES.glob("*.dart")):
            body = read(page)
            self.assertNotIn("testMode: true", body, page.name)
            self.assertNotIn("setTestAdsEnabled(true)", body, page.name)

    def test_one_import_for_a_screen(self):
        barrel = example("ads.dart")
        for name in ("ad_core", "ad_calls", "ad_gate", "ad_slot", "ad_types"):
            self.assertIn("export '%s.dart';" % name, barrel)


if __name__ == "__main__":
    unittest.main()
