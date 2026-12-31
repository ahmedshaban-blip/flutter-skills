#!/usr/bin/env python3
"""Smoke suite for hillclimb.py - stdlib unittest only.

Run from the skill root:
    python -m unittest discover -s test -p "test_*.py" -v
"""
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import hillclimb as hc  # noqa: E402


# ---------- fixtures ----------

def write_png(path, rgb=(255, 0, 0), w=8, h=8):
    """A real, Pillow-readable PNG built with zlib/struct - no Pillow needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(blob)


def png_bytes(rgb=(255, 0, 0), w=8, h=8):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def run_cli_both(*args):
    """Run the CLI in-process and keep stderr too, because die() writes there."""
    argv = ["hillclimb"] + [str(a) for a in args]
    saved = sys.argv
    sys.argv = argv
    out, err = io.StringIO(), io.StringIO()
    code = 0
    try:
        with redirect_stdout(out), redirect_stderr(err):
            hc.main()
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    finally:
        sys.argv = saved
    return code, out.getvalue(), err.getvalue()


def make_run(tmp, screen="Checkout", criteria="clarity,layout", themes="light,dark"):
    run = os.path.join(tmp, "run")
    os.makedirs(run, exist_ok=True)
    hc.dump(os.path.join(run, "config.json"), {
        "screen": screen, "criteria": criteria.split(","), "rounds": 4,
        "themes": themes.split(","), "states": [], "settled": [], "created": hc.now(),
    })
    return run


def make_shots(run, label, themes=("light", "dark"), rgb=None):
    for i, theme in enumerate(themes):
        color = rgb if rgb is not None else (30 * (i + 1), 60, 90)
        write_png(os.path.join(run, "shots", label, theme, "screen.png"), rgb=color)


def run_cli(*args):
    """Run hillclimb's CLI in-process; return (exit_code, stdout)."""
    argv = ["hillclimb"] + [str(a) for a in args]
    saved = sys.argv
    sys.argv = argv
    buf = io.StringIO()
    code = 0
    try:
        with redirect_stdout(buf):
            hc.main()
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    finally:
        sys.argv = saved
    return code, buf.getvalue()


def score_reply(criteria="clarity,layout", overall=7):
    scores = {c: overall for c in criteria.split(",")}
    scores["overall"] = overall
    return json.dumps({
        "verdict": "fine", "scores": scores, "findings": [], "strengths": [],
    })


def compare_reply(better, regressions=None, criteria="clarity,layout"):
    b = {c: better for c in criteria.split(",")}
    b["overall"] = better
    return json.dumps({
        "better": b, "why": "because", "regressions": regressions or [],
    })


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hc-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.run = make_run(self.tmp)

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def load(self, *parts):
        return json.load(open(os.path.join(self.run, *parts), encoding="utf-8"))

    def exists(self, *parts):
        return os.path.exists(os.path.join(self.run, *parts))


# ---------- M1: single baseline, noise is constant 1 ----------

class M1Baseline(Fixture):
    def test_help_lists_no_noise_subcommand(self):
        code, out = run_cli("--help")
        self.assertEqual(code, 0)
        self.assertNotIn("noise", out)
        self.assertNotIn("0b", out)

    def test_unknown_noise_subcommand_fails(self):
        code, out = run_cli("noise", self.run)
        self.assertNotEqual(code, 0)

    def test_label_picking_skips_0b(self):
        hc.dump(os.path.join(self.run, "rounds", "0", "verdict.json"),
                {"complete": True, "kind": "score", "criteria": ["clarity"]})
        self.assertEqual(hc.pick_label(self.run), "1")

    def test_walkthrough_has_no_0b_step(self):
        make_shots(self.run, "0")
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "0", "prompt.md"))
        # the printed paths carry the random run dir: check the text, not the path
        self.assertNotIn("0b", out.replace(self.tmp, "<run>"))

        reply = self.write("reply-0.txt", score_reply())
        code, out = run_cli("finish", self.run, "0", reply)
        self.assertEqual(code, 0, out)
        self.assertIn("start", out)
        self.assertNotIn("0b", out.replace(self.tmp, "<run>"))

        make_shots(self.run, "1", rgb=(9, 9, 9))
        code, out = run_cli("start", self.run, "--golden", "--label", "1")
        self.assertEqual(code, 0, out)
        self.assertNotIn("0b", out.replace(self.tmp, "<run>"))


# ---------- M2: alternating A/B sides + bias watch ----------

class M2BlindMapping(Fixture):
    def test_mapping_for_parity(self):
        self.assertEqual(hc.mapping_for("1"), {"A": "new", "B": "kept"})
        self.assertEqual(hc.mapping_for("2"), {"A": "kept", "B": "new"})
        self.assertEqual(hc.mapping_for("3"), {"A": "new", "B": "kept"})

    def test_compare_briefs_alternate_the_new_side(self):
        make_shots(self.run, "0")
        expected = {1: "A", 2: "B", 3: "A", 4: "B"}
        for n in range(1, 5):
            make_shots(self.run, str(n), rgb=(n * 10, 20, 30))
            code, out = run_cli("brief", self.run, str(n), "--compare", "0", "--no-clip")
            self.assertEqual(code, 0, out)
            mapping = self.load("rounds", str(n), "mapping.json")
            new_side = "A" if mapping["A"] == "new" else "B"
            self.assertEqual(new_side, expected[n], mapping)

    def test_bias_warning_after_three_same_picks(self):
        hc.dump(hc.picks_path(self.run), {"1": "A", "2": "A", "3": "A"})
        self.assertIn("position bias", hc.bias_warning(self.run))

    def test_no_bias_warning_when_picks_mix(self):
        hc.dump(hc.picks_path(self.run), {"1": "A", "2": "B", "3": "A"})
        self.assertIsNone(hc.bias_warning(self.run))

    def test_logs_prints_the_bias_warning(self):
        hc.dump(os.path.join(self.run, "rounds", "0", "verdict.json"),
                {"complete": True, "kind": "score", "criteria": ["clarity"], "scores": {"overall": 7}})
        hc.dump(hc.picks_path(self.run), {"1": "A", "2": "A", "3": "A"})
        code, out = run_cli("logs", self.run)
        self.assertEqual(code, 0, out)
        self.assertIn("position bias", out)


# ---------- M3: pairwise-first; scores only at baseline and final ----------

class M3Pairwise(Fixture):
    def baseline(self):
        make_shots(self.run, "0")
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "0", "prompt.md"))
        self.assertFalse(self.exists("rounds", "0", "prompt-compare.md"))
        code, out = run_cli("finish", self.run, "0", self.write("r0.txt", score_reply("clarity,layout", 6)))
        self.assertEqual(code, 0, out)

    def test_baseline_is_one_score_pass(self):
        self.baseline()
        verdict = self.load("rounds", "0", "verdict.json")
        self.assertTrue(verdict["complete"])
        self.assertEqual(verdict["scores"]["overall"], 6)

    def test_round_one_writes_a_compare_prompt_not_a_score(self):
        self.baseline()
        make_shots(self.run, "1", rgb=(10, 20, 30))
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "1", "prompt-compare.md"))
        self.assertFalse(self.exists("rounds", "1", "prompt.md"))
        self.assertIn("--compare", out)

    def test_pick_new_keeps_and_no_score_artifact(self):
        self.baseline()
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        code, out = run_cli("finish", self.run, "1", "--compare", self.write("c1.txt", compare_reply("A")))
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())
        self.assertFalse(self.exists("rounds", "1", "verdict.json"))
        self.assertEqual(hc.last_kept(self.run, exclude="1"), "0")

    def test_pick_same_defers_to_skeptic(self):
        self.baseline()
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        code, out = run_cli("finish", self.run, "1", "--compare", self.write("c1s.txt", compare_reply("same")))
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "1", "skeptic-prompt.md"))

    def test_final_reuses_last_kept_captures(self):
        self.baseline()
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "1", "--compare", self.write("c1.txt", compare_reply("A")))
        code, out = run_cli("start", self.run, "--label", "final")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "final", "prompt.md"))
        code, out = run_cli("finish", self.run, "final", self.write("rf.txt", score_reply("clarity,layout", 9)))
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "final", "verdict.json"))

    def test_two_round_climb_then_final_renders(self):
        self.baseline()
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        code, out = run_cli("finish", self.run, "1", "--compare", self.write("c1.txt", compare_reply("A")))
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())
        self.assertFalse(self.exists("rounds", "1", "verdict.json"))

        make_shots(self.run, "2", rgb=(40, 50, 60))
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load("rounds", "2", "mapping.json")["A"], "kept")
        code, out = run_cli("finish", self.run, "2", "--compare", self.write("c2.txt", compare_reply("B")))
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())
        self.assertEqual(hc.last_kept(self.run, exclude="2"), "1")

        run_cli("start", self.run, "--label", "final")
        run_cli("finish", self.run, "final", self.write("rf.txt", score_reply("clarity,layout", 9)))

        code, out = run_cli("logs", self.run)
        self.assertEqual(code, 0, out)
        self.assertIn("kept", out)
        code, out = run_cli("compare-html", self.run, "2", "--kept", "1")
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.exists(os.path.join(self.run, "review-2.html")))


# ---------- M4: evidence-first compare + regression gate ----------

def compare_with(overall, regressions, criteria="clarity,layout"):
    b = {c: overall for c in criteria.split(",")}
    b["overall"] = overall
    return json.dumps({"better": b, "why": "because", "regressions": regressions})


class M4RegressionGate(Fixture):
    def _round_one(self, reply_text, fname):
        make_shots(self.run, "0")
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply("clarity,layout", 6)))
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        return run_cli("finish", self.run, "1", "--compare", self.write(fname, reply_text))

    def test_clean_keep(self):
        code, out = self._round_one(compare_with("A", []), "ok.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())

    def test_regressions_in_new_capture_block_despite_pick(self):
        reply = compare_with("A", [
            {"worse_in": "A", "evidence": "A: bottom bar", "what": "overlaps content"},
            {"worse_in": "A", "evidence": "A: header", "what": "clipped title"},
        ])
        code, out = self._round_one(reply, "reg.txt")
        self.assertNotEqual(code, 0)
        self.assertIn("revert", out.lower())
        self.assertIn("overlaps content", out)
        self.assertFalse(self.exists("rounds", "1", "skeptic-prompt.md"))

    def test_regression_in_kept_capture_does_not_block(self):
        reply = compare_with("A", [{"worse_in": "B", "evidence": "B: header", "what": "cramped"}])
        code, out = self._round_one(reply, "regb.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())

    def test_same_defers_to_a_skeptic_pass(self):
        code, out = self._round_one(compare_with("same", []), "same.txt")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("rounds", "1", "skeptic-prompt.md"))

    def test_missing_evidence_is_pending(self):
        reply = compare_with("A", [{"worse_in": "A", "evidence": "A: somewhere"}])
        code, out = self._round_one(reply, "bad.txt")
        self.assertEqual(code, hc.PENDING)
        self.assertIn("regression missing evidence", out)
        verdict = self.load("rounds", "1", "compare-verdict.json")
        self.assertFalse(verdict["complete"])

    def test_compare_template_lists_regressions_first(self):
        text = open(os.path.join(ROOT, "assets", "compare.md"), encoding="utf-8").read()
        self.assertLess(text.index("regressions"), text.index('"better"'))


# ---------- M5: free design lint ----------

class M5Lint(Fixture):
    def lib(self, content, name="screen.dart"):
        d = os.path.join(self.tmp, "lib")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(content)
        return p

    def test_all_four_checks_fire_with_file_line(self):
        p = self.lib(
            "class S { Widget b() {\n"
            "  return Column(children: [\n"
            "    Text('x', style: TextStyle(fontSize: 18)),\n"
            "    Container(color: Color(0xFF123456)),\n"
            "    IconButton(icon: Icon(Icons.add), onPressed: () {}),\n"
            "    SizedBox(width: 32, height: 32),\n"
            "  ]);\n}\n}\n")
        code, out = run_cli("lint", self.run, "--path", os.path.join(self.tmp, "lib"))
        self.assertEqual(code, 0, out)
        for check in ("raw-fontsize", "hardcoded-color", "touch-target", "text-scale"):
            self.assertIn(check, out)
        self.assertIn(f"{p}:3", out)
        self.assertGreaterEqual(self.load("lint.json")["suspects"], 3)

    def test_spacer_sizedbox_near_button_is_not_flagged(self):
        self.lib(
            "class S { Widget b(BuildContext c) {\n"
            "  final s = MediaQuery.textScalerOf(c);\n"
            "  return Column(children: [\n"
            "    ElevatedButton(onPressed: () {}, child: const Text('Save')),\n"
            "    const SizedBox(height: 12),\n"
            "    SizedBox(width: 8),\n"
            "  ]);\n}\n}\n")
        code, out = run_cli("lint", self.run, "--path", os.path.join(self.tmp, "lib"))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load("lint.json")["suspects"], 0)
        self.assertIn("lint OK", out)

    def test_clean_fixture_has_no_suspects(self):
        self.lib(
            "class S { Widget b(BuildContext c) {\n"
            "  final s = MediaQuery.textScalerOf(c);\n"
            "  return Text('x', style: Theme.of(c).textTheme.bodyMedium);\n"
            "}\n}\n")
        code, out = run_cli("lint", self.run, "--path", os.path.join(self.tmp, "lib"))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load("lint.json")["suspects"], 0)
        self.assertIn("lint OK", out)

    def test_theme_file_is_whitelisted(self):
        self.lib("var x = TextStyle(fontSize: 18);\nvar c = Color(0xFF000000);\n", name="app_theme.dart")
        run_cli("lint", self.run, "--path", os.path.join(self.tmp, "lib"))
        self.assertEqual(self.load("lint.json")["suspects"], 0)

    def test_strict_exits_on_suspects(self):
        self.lib("var x = TextStyle(fontSize: 18);")
        code, out = run_cli("lint", self.run, "--path", os.path.join(self.tmp, "lib"), "--strict")
        self.assertEqual(code, 1)

    def test_start_runs_lint_and_strict_aborts_before_capture(self):
        self.lib("var x = TextStyle(fontSize: 18);")
        make_shots(self.run, "0")
        code, out = run_cli("start", self.run, "--golden", "--lint-path", os.path.join(self.tmp, "lib"))
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("lint.json"))
        os.remove(os.path.join(self.run, "rounds", "0", "prompt.md"))
        code, out = run_cli("start", self.run, "--golden", "--lint-path", os.path.join(self.tmp, "lib"), "--strict")
        self.assertEqual(code, 1)
        self.assertFalse(self.exists("rounds", "0", "prompt.md"))


# ---------- M6: phantom-change guard ----------

class M6Phantom(Fixture):
    def _baseline(self):
        make_shots(self.run, "0")
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply()))

    def test_identical_capture_is_refused_as_phantom(self):
        self._baseline()
        make_shots(self.run, "1")  # identical content plus identity to round 0
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, hc.PENDING)
        self.assertIn("PHANTOM", out)
        self.assertFalse(self.exists("rounds", "1", "prompt-compare.md"))

    def test_one_changed_theme_proceeds_and_is_named(self):
        self._baseline()
        write_png(os.path.join(self.run, "shots", "1", "light", "screen.png"), rgb=(200, 10, 10))
        write_png(os.path.join(self.run, "shots", "1", "dark", "screen.png"), rgb=(60, 60, 90))
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertIn("light", out)
        self.assertTrue(self.exists("rounds", "1", "prompt-compare.md"))


# ---------- M7: conditional skeptic follow-up ----------

def skeptic_reply(confirmed=None, retracted=None, notes=""):
    return json.dumps({"confirmed": confirmed or [], "retracted": retracted or [], "notes": notes})


class M7Skeptic(Fixture):
    def _trigger(self, compare_text, fname):
        make_shots(self.run, "0")
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply()))
        make_shots(self.run, "1", rgb=(10, 20, 30))
        run_cli("start", self.run, "--golden")
        return run_cli("finish", self.run, "1", "--compare", self.write(fname, compare_text))

    def _sk(self, text, fname="sk.txt"):
        return run_cli("finish", self.run, "1", "--skeptic", self.write(fname, text))

    def test_same_nothing_concrete_reverts_clean(self):
        code, out = self._trigger(compare_with("same", []), "s.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("skeptic", out.lower())
        code, out = self._sk(skeptic_reply())
        self.assertEqual(code, 1)
        self.assertIn("clean same", out)

    def test_same_with_confirmed_regression_reverts_quoting_evidence(self):
        self._trigger(compare_with("same", []), "s2.txt")
        sk = skeptic_reply(confirmed=[{"evidence": "A: header", "what": "overlaps the title"}])
        code, out = self._sk(sk, "sk2.txt")
        self.assertEqual(code, 1)
        self.assertIn("overlaps the title", out)

    def test_single_regression_retracted_keeps(self):
        reply = compare_with("A", [{"worse_in": "A", "evidence": "A: tabs", "what": "crowded"}])
        code, out = self._trigger(reply, "sr.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("skeptic", out.lower())
        sk = skeptic_reply(retracted=[{"evidence": "A: tabs", "why": "B is equally crowded"}])
        code, out = self._sk(sk, "sk3.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())
        self.assertEqual(hc.last_kept(self.run), "1")

    def test_single_regression_confirmed_reverts(self):
        reply = compare_with("A", [{"worse_in": "A", "evidence": "A: tabs", "what": "crowded"}])
        self._trigger(reply, "sr2.txt")
        sk = skeptic_reply(confirmed=[{"evidence": "A: tabs", "what": "crowded"}])
        code, out = self._sk(sk, "sk4.txt")
        self.assertEqual(code, 1)
        self.assertIn("revert", out.lower())

    def test_skeptic_unparseable_block_is_pending(self):
        self._trigger(compare_with("same", []), "sp.txt")
        code, out = self._sk("no json here", "skp.txt")
        self.assertEqual(code, hc.PENDING)
        self.assertIn("no JSON block", out)

    def test_skeptic_missing_evidence_is_pending(self):
        self._trigger(compare_with("same", []), "sp2.txt")
        code, out = self._sk(skeptic_reply(confirmed=[{"evidence": "A: x"}]), "skp2.txt")
        self.assertEqual(code, hc.PENDING)
        self.assertIn("skeptic evidence missing", out)

    def test_clean_keep_never_calls_the_skeptic(self):
        code, out = self._trigger(compare_with("A", []), "clean.txt")
        self.assertEqual(code, 0, out)
        self.assertIn("keep", out.lower())
        self.assertFalse(self.exists("rounds", "1", "skeptic-prompt.md"))


# ---------- M-api: the judge never shares the builder's model family ----------

class ApiGuard(unittest.TestCase):
    def _with_orch(self, value):
        old = os.environ.get("HILLCLIMB_ORCHESTRATOR")
        os.environ["HILLCLIMB_ORCHESTRATOR"] = value
        return old

    def _restore(self, old):
        if old is None:
            os.environ.pop("HILLCLIMB_ORCHESTRATOR", None)
        else:
            os.environ["HILLCLIMB_ORCHESTRATOR"] = old

    def test_gemini_refused_when_orchestrator_is_gemini(self):
        old = self._with_orch("gemini")
        try:
            with self.assertRaises(SystemExit):
                hc._call_vision_api("gemini", "p", [])
        finally:
            self._restore(old)

    def test_openai_refused_when_orchestrator_is_codex(self):
        old = self._with_orch("codex")
        try:
            with self.assertRaises(SystemExit):
                hc._call_vision_api("openai", "p", [])
        finally:
            self._restore(old)

    def test_openai_allowed_when_orchestrator_is_gemini(self):
        old = self._with_orch("gemini")
        try:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                with self.assertRaises(SystemExit):
                    hc._call_vision_api("openai", "p", [])
            self.assertNotIn("refused", err.getvalue())
            self.assertIn("OPENAI_API_KEY", err.getvalue())
        finally:
            self._restore(old)


# ---------- M8: hc discover & interactive states ----------

SAMPLE_FLUTTER_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" text="" resource-id="" class="android.widget.FrameLayout" bounds="[0,0][1080,2400]" clickable="false">
    <node index="1" text="" resource-id="status_bar" bounds="[0,0][1080,60]" clickable="true" />
    <node index="2" text="" resource-id="btn_filter_sheet" content-desc="Filters" bounds="[860,120][1040,216]" clickable="true" />
    <node index="3" text="" resource-id="" content-desc="Show Details" bounds="[40,400][500,520]" clickable="true" />
    <node index="4" text="" resource-id="" content-desc="" bounds="[920,2000][1040,2120]" clickable="true" />
    <node index="5" text="" resource-id="nav_bar" bounds="[0,2340][1080,2400]" clickable="true" />
  </node>
</hierarchy>
"""

SCROLLABLE_FLUTTER_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" bounds="[0,0][1080,2400]" clickable="false" scrollable="false">
    <node index="1" bounds="[0,240][1080,440]" scrollable="true" />
    <node index="2" bounds="[0,240][1080,2100]" scrollable="true" />
  </node>
</hierarchy>
"""


class M8DiscoverAndStates(Fixture):
    def test_discover_parses_flutter_semantics_and_filters_chrome(self):
        xml_path = self.write("ui.xml", SAMPLE_FLUTTER_XML)
        code, out = run_cli("discover", self.run, "--xml-file", xml_path)
        self.assertEqual(code, 0, out)
        self.assertTrue(self.exists("discovered.json"))
        disc = self.load("discovered.json")
        self.assertEqual(disc["count"], 3)
        elems = disc["elements"]
        self.assertEqual(elems[0]["tap_type"], "id")
        self.assertEqual(elems[0]["target"], "btn_filter_sheet")
        self.assertEqual(elems[1]["tap_type"], "label")
        self.assertEqual(elems[1]["target"], "Show Details")
        self.assertEqual(elems[2]["tap_type"], "rel")
        self.assertEqual(elems[2]["rel"], [0.9074, 0.8583])

    def test_discover_respects_limit_while_saving_full_list(self):
        xml_path = self.write("ui.xml", SAMPLE_FLUTTER_XML)
        code, out = run_cli("discover", self.run, "--xml-file", xml_path, "--limit", "1")
        self.assertEqual(code, 0, out)
        self.assertIn("showing first 1 of 3", out)
        self.assertEqual(self.load("discovered.json")["count"], 3)

    def test_state_add_from_pick_with_scroll_before_and_lifecycle(self):
        xml_path = self.write("ui.xml", SAMPLE_FLUTTER_XML)
        run_cli("discover", self.run, "--xml-file", xml_path)

        code, out = run_cli("state", self.run, "add", "Filter Sheet", "--pick", "1", "--reset", "back", "--scroll-before", "2")
        self.assertEqual(code, 0, out)
        code, out = run_cli("state", self.run, "add", "Details Card", "--pick", "2", "--reset", "tap_again")
        self.assertEqual(code, 0, out)

        cfg = self.load("config.json")
        self.assertEqual(len(cfg["states"]), 2)
        self.assertEqual(cfg["states"][0]["name"], "filter-sheet")
        self.assertEqual(cfg["states"][0]["scroll_before"], 2)
        self.assertEqual(cfg["states"][1]["reset"], "tap_again")

        code, out = run_cli("state", self.run, "list")
        self.assertEqual(code, 0, out)
        self.assertIn("scroll_before=2", out)

        code, out = run_cli("state", self.run, "remove", "filter-sheet")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.load("config.json")["states"]), 1)

        code, out = run_cli("state", self.run, "clear")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.load("config.json")["states"]), 0)

    def test_phantom_guard_detects_change_in_state_image_only(self):
        make_shots(self.run, "0")
        write_png(os.path.join(self.run, "shots", "0", "light", "state-filter-sheet.png"), rgb=(10, 10, 10))
        write_png(os.path.join(self.run, "shots", "0", "dark", "state-filter-sheet.png"), rgb=(15, 15, 15))
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply()))

        make_shots(self.run, "1")
        write_png(os.path.join(self.run, "shots", "1", "light", "state-filter-sheet.png"), rgb=(200, 40, 40))
        write_png(os.path.join(self.run, "shots", "1", "dark", "state-filter-sheet.png"), rgb=(15, 15, 15))
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertNotIn("PHANTOM", out)


# ---------- M9: delta token filter with base theme context ----------

class M9DeltaUploadFilter(Fixture):
    def _setup_two_states(self):
        make_shots(self.run, "0")
        write_png(os.path.join(self.run, "shots", "0", "light", "state-sheet.png"), rgb=(20, 20, 20))
        write_png(os.path.join(self.run, "shots", "0", "dark", "state-sheet.png"), rgb=(25, 25, 25))
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply()))

        # Round 1: base screens unchanged, ONLY light/state-sheet.png changed
        make_shots(self.run, "1")
        write_png(os.path.join(self.run, "shots", "1", "light", "state-sheet.png"), rgb=(240, 20, 20))
        write_png(os.path.join(self.run, "shots", "1", "dark", "state-sheet.png"), rgb=(25, 25, 25))

    def test_delta_filter_includes_base_theme_context_by_default(self):
        self._setup_two_states()
        code, out = run_cli("start", self.run, "--golden")
        self.assertEqual(code, 0, out)
        self.assertIn("1 changed + 1 base context", out)
        staged_a = sorted(os.listdir(os.path.join(self.run, "upload", "1", "A")))
        self.assertEqual(staged_a, ["light_screen.png", "light_state-sheet.png"])
        mapping = self.load("rounds", "1", "mapping.json")
        self.assertEqual(mapping["staged_count"], 2)
        self.assertEqual(mapping["base_context_count"], 1)
        self.assertEqual(mapping["skipped_unchanged"], 2)

    def test_strict_delta_stages_only_changed_image(self):
        self._setup_two_states()
        code, out = run_cli("start", self.run, "--golden", "--strict-delta")
        self.assertEqual(code, 0, out)
        staged_a = os.listdir(os.path.join(self.run, "upload", "1", "A"))
        self.assertEqual(staged_a, ["light_state-sheet.png"])
        mapping = self.load("rounds", "1", "mapping.json")
        self.assertEqual(mapping["staged_count"], 1)
        self.assertEqual(mapping["skipped_unchanged"], 3)

    def test_all_states_flag_disables_delta_filter(self):
        self._setup_two_states()
        code, out = run_cli("start", self.run, "--golden", "--all-states")
        self.assertEqual(code, 0, out)
        self.assertNotIn("skipped", out)
        staged_a = os.listdir(os.path.join(self.run, "upload", "1", "A"))
        self.assertEqual(len(staged_a), 4)


# ---------- M10: upgraded HTML report + interactive slider + 2-color diff ----------

class M10SummaryHtmlReport(Fixture):
    def test_summary_report_compares_baseline_to_final_and_escapes_html(self):
        make_shots(self.run, "0")
        write_png(os.path.join(self.run, "shots", "0", "light", "state-dialog.png"), rgb=(10, 10, 10))
        run_cli("start", self.run, "--golden")
        r0 = json.dumps({
            "verdict": "Needs <BottomSheet> & padding fix",
            "scores": {"clarity": 5, "layout": 5, "overall": 5},
            "findings": [{
                "criterion": "layout", "severity": "high",
                "evidence": "<Dialog> header", "defect": "Clipped <Text>", "fix": "Wrap in <SingleChildScrollView>",
            }],
            "strengths": ["Clean <AppBar>"],
        })
        run_cli("finish", self.run, "0", self.write("r0.txt", r0))

        make_shots(self.run, "1", rgb=(50, 60, 70))
        write_png(os.path.join(self.run, "shots", "1", "light", "state-dialog.png"), rgb=(90, 90, 90))
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "1", "--compare", self.write("c1.txt", compare_reply("A")))

        run_cli("start", self.run, "--label", "final")
        run_cli("finish", self.run, "final", self.write("rf.txt", score_reply("clarity,layout", 9)))

        code, out = run_cli("compare-html", self.run)
        self.assertEqual(code, 0, out)
        summary_path = os.path.join(self.run, "review-summary.html")
        self.assertTrue(os.path.exists(summary_path))
        html_text = open(summary_path, encoding="utf-8").read()
        self.assertIn("Full Climb Summary", html_text)
        self.assertIn("Progression Timeline", html_text)
        self.assertIn("State: dialog", html_text)
        self.assertIn("+4", html_text)
        self.assertIn("cmp-range", html_text)
        self.assertIn("cmp-hold-wrap", html_text)
        self.assertIn("&lt;BottomSheet&gt;", html_text)
        self.assertNotIn("Needs <BottomSheet>", html_text)

    def test_diff_heatmap_masks_status_bar_noise(self):
        if not hc._has_pillow():
            self.skipTest("Pillow not installed")
        from PIL import Image
        a_path = os.path.join(self.tmp, "a.png")
        b_path = os.path.join(self.tmp, "b.png")
        out_path = os.path.join(self.tmp, "diff.png")
        im_a = Image.new("RGB", (100, 200), (240, 240, 240))
        im_b = Image.new("RGB", (100, 200), (240, 240, 240))
        for x in range(100):
            for y in range(6):
                im_b.putpixel((x, y), (20, 20, 20))
        im_a.save(a_path)
        im_b.save(b_path)
        ok, pct = hc._make_diff_heatmap(a_path, b_path, out_path)
        self.assertTrue(ok)
        self.assertEqual(pct, 0.0)


# ---------- M11: mocked integration test for _capture_interactive_states ----------

class M11InteractiveCaptureMock(Fixture):
    def test_capture_states_tap_reset_and_scroll_before(self):
        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        base_img = png_bytes((10, 20, 30))
        sheet_img = png_bytes((200, 10, 10))
        base_fp = hc._content_fingerprint(base_img)

        states = [
            {"name": "filter-sheet", "tap": "btn_filter_sheet", "tap_type": "id", "reset": "back", "wait_ms": 150},
            {"name": "details-card", "tap": "Show Details", "tap_type": "label", "reset": "tap_again", "wait_ms": 150, "scroll_before": 1},
        ]
        adb_calls = []

        def fake_adb(args_list, device=None):
            adb_calls.append(args_list)
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        caps = iter([sheet_img, base_img, sheet_img, base_img])
        taken = []

        with mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_dump_ui_xml", return_value=SAMPLE_FLUTTER_XML), \
             mock.patch.object(hc, "_switch_app_theme", return_value="uimode"), \
             mock.patch.object(hc, "_wait_until_settled", side_effect=lambda dev=None, **kw: next(caps)), \
             mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(caps)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(states, "emulator-5554", "light", "light", theme_dir, 1080, 2400, base_fp, taken)

        self.assertEqual(len(taken), 2)
        self.assertTrue(os.path.exists(os.path.join(theme_dir, "state-filter-sheet.png")))
        self.assertTrue(os.path.exists(os.path.join(theme_dir, "state-details-card.png")))

        self.assertIn(["shell", "input", "tap", "950", "168"], adb_calls)
        self.assertIn(["shell", "input", "keyevent", "4"], adb_calls)
        self.assertEqual(adb_calls.count(["shell", "input", "tap", "270", "460"]), 2)
        swipe_calls = [c for c in adb_calls if len(c) >= 3 and c[2] == "swipe"]
        self.assertEqual(len(swipe_calls), 2)


# ---------- M12: auto-scroll detection, Semantics bounds locking & exact shift matching ----------

class M12ExactScroll(Fixture):
    def test_parse_scroll_arg(self):
        self.assertEqual(hc._parse_scroll_arg("auto"), ("auto", hc.AUTO_SCROLL_MAX_PAGES))
        self.assertEqual(hc._parse_scroll_arg("0"), ("fixed", 0))
        self.assertEqual(hc._parse_scroll_arg("off"), ("fixed", 0))
        self.assertEqual(hc._parse_scroll_arg("3"), ("fixed", 3))

    def test_detect_scrollable_bounds_picks_vertical_list_and_ignores_carousel(self):
        bounds = hc._detect_scrollable_bounds(SCROLLABLE_FLUTTER_XML, 1080, 2400)
        self.assertEqual(bounds, (240, 2100))
        self.assertIsNone(hc._detect_scrollable_bounds(SAMPLE_FLUTTER_XML, 1080, 2400))

    def test_find_scroll_shift_exact_with_scrollbar_and_repeating_cards(self):
        if not hc._has_pillow():
            self.skipTest("Pillow not installed")
        from PIL import Image, ImageDraw
        w, h = 200, 400
        header_h, footer_y = 40, 360
        vp_h = footer_y - header_h  # 320px
        # Build a tall virtual list (700px) with distinct colored cards so repeating geometry still aligns uniquely
        tall = Image.new("RGB", (w, 700), (245, 245, 245))
        draw = ImageDraw.Draw(tall)
        for idx in range(7):
            y0 = idx * 95 + 10
            tone = (40 + idx * 28, 80 + (idx * 19) % 140, 200 - idx * 20)
            draw.rectangle([20, y0, w - 20, y0 + 75], fill=tone)
            draw.rectangle([30 + idx * 14, y0 + 20, 60 + idx * 14, y0 + 55], fill=(255, 255, 255))

        def render_frame(offset_y, sb_y):
            frame = Image.new("RGB", (w, h), (30, 30, 30))
            frame.paste(tall.crop((0, offset_y, w, offset_y + vp_h)), (0, header_h))
            # Draw a moving scrollbar inside the right 4% edge (must be ignored by margin crop)
            d = ImageDraw.Draw(frame)
            d.rectangle([w - 6, sb_y, w - 1, sb_y + 60], fill=(120, 120, 120))
            return frame

        im1 = render_frame(0, 60)
        im2 = render_frame(137, 190)
        shift, mae = hc._find_scroll_shift(im1, im2, header_h, footer_y)
        self.assertEqual(shift, 137)
        self.assertLess(mae, 2.0)

    def test_scroll_cap_emits_resume_warning_when_not_at_end(self):
        out_dir = os.path.join(self.run, "shots", "0")
        os.makedirs(out_dir, exist_ok=True)
        state_path = os.path.join(out_dir, "scroll_state.json")
        # settled baseline, the transient check's second frame, then the two scroll steps
        caps = iter([png_bytes((10, 10, 10)), png_bytes((90, 90, 90)), png_bytes((180, 180, 180)),
                     png_bytes((240, 240, 240))])
        buf = io.StringIO()
        taken = []
        with redirect_stdout(buf), \
             mock.patch.object(hc, "adb", return_value=mock.Mock(returncode=0, stdout=b"", stderr=b"")), \
             mock.patch.object(hc, "_adb_size", return_value=(1080, 2400)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", return_value=(SCROLLABLE_FLUTTER_XML, None)), \
             mock.patch.object(hc, "_switch_app_theme", return_value="uimode"), \
             mock.patch.object(hc, "_wait_until_settled", side_effect=lambda dev=None, **kw: next(caps)), \
             mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(caps)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_for_device(
                self.run, "0", "emulator-5554", "", ["light"], "fixed", 2, False, False,
                False, out_dir, {}, state_path, taken, [], states=[],
            )
        out = buf.getvalue()
        self.assertIn("SCROLL_CAP_REACHED", out)
        self.assertIn("--resume --scroll 3", out)


# ---------- M13: multi-step form fill, transient-screen preflight & duplicate-dark guard ----------

MULTISTEP_FORM_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" class="android.widget.FrameLayout" bounds="[0,0][1080,2340]">
    <node index="1" class="android.widget.EditText" editable="true" clickable="true" enabled="true"
          bounds="[72,960][1008,1120]" />
    <node index="2" class="android.widget.EditText" editable="true" clickable="true" enabled="true"
          bounds="[72,1200][1008,1360]" />
    <node index="3" class="android.widget.Button" content-desc="Continue" clickable="true" enabled="true"
          bounds="[72,1420][1008,1560]" />
  </node>
</hierarchy>
"""


class M13SmartCaptureGuards(Fixture):
    def test_discover_marks_inputs_and_suggests_multistep_fill_command(self):
        xml_path = os.path.join(self.tmp, "register.xml")
        with open(xml_path, "w", encoding="utf-8") as fh:
            fh.write(MULTISTEP_FORM_XML)
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_discover(hc.argparse.Namespace(run_dir=self.run, xml_file=xml_path, all=False, limit=25))
        out = buf.getvalue()
        self.assertIn("[input]", out)
        self.assertIn("Multi-step form detected", out)
        self.assertIn('--fill "#1=sample1"', out)
        self.assertIn('--fill "#2=sample2"', out)
        self.assertIn("--hide-keyboard", out)

    def test_state_add_fill_and_capture_sequence(self):
        hc.cmd_plan(hc.argparse.Namespace(
            run_dir=self.run, screen="Register", criteria="clarity,layout", rounds=2, themes="light,dark",
        ))
        xml_path = os.path.join(self.tmp, "register.xml")
        with open(xml_path, "w", encoding="utf-8") as fh:
            fh.write(MULTISTEP_FORM_XML)
        with redirect_stdout(io.StringIO()):
            hc.cmd_discover(hc.argparse.Namespace(run_dir=self.run, xml_file=xml_path, all=False, limit=25))
            hc.cmd_state(hc.argparse.Namespace(
                run_dir=self.run, action="add", name="step-2", pick=3,
                tap=None, tap_id=None, tap_rel=None, reset="back",
                scroll_before=0, wait_ms=500,
                fill=["#1=Ahmed Test", "#2=ahmed@example.com"],
                hide_keyboard=True,
            ))

        cfg = hc.load(os.path.join(self.run, "config.json"))
        self.assertEqual(len(cfg["states"]), 1)
        st = cfg["states"][0]
        self.assertTrue(st["hide_keyboard"])
        self.assertEqual(len(st["fill"]), 2)
        self.assertEqual(st["fill"][0]["text"], "Ahmed Test")

        # Verify ADB execution order: tap input1 -> text -> tap input2 -> text -> hide_kb(BACK) -> tap Continue -> reset(BACK)
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        taken = []
        with redirect_stdout(io.StringIO()), \
             mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_dump_ui_xml", return_value=MULTISTEP_FORM_XML), \
             mock.patch.object(hc, "_adb_screencap", return_value=png_bytes((40, 80, 120))), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(
                cfg["states"], "device-1", "light", "light", theme_dir, 1080, 2340, None, taken,
            )

        self.assertEqual(len(taken), 1)
        self.assertTrue(os.path.exists(os.path.join(theme_dir, "state-step-2.png")))
        # Check exact sequence of commands
        self.assertIn(["shell", "input", "text", "Ahmed%sTest"], adb_calls)
        self.assertIn(["shell", "input", "text", "ahmed@example.com"], adb_calls)
        idx_text2 = adb_calls.index(["shell", "input", "text", "ahmed@example.com"])
        idx_kb = adb_calls.index(["shell", "input", "keyevent", "4"], idx_text2)
        idx_continue = adb_calls.index(["shell", "input", "tap", "540", "1490"], idx_kb)
        self.assertLess(idx_text2, idx_kb)
        self.assertLess(idx_kb, idx_continue)

    def test_preflight_detects_transient_screen_unless_guarded(self):
        splash_file = os.path.join(self.tmp, "splash_screen.dart")
        with open(splash_file, "w", encoding="utf-8") as fh:
            fh.write(
                "class SplashScreen {\n"
                "  void init() { Future.delayed(Duration(seconds: 1), () => Navigator.pushReplacement(ctx, r)); }\n"
                "}\n"
            )
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_preflight(hc.argparse.Namespace(target=splash_file, strict=False))
        self.assertIn("transient-screen", buf.getvalue())
        self.assertIn("HILLCLIMB_HOLD", buf.getvalue())

        # Once guarded with HILLCLIMB_HOLD, preflight should stay quiet
        with open(splash_file, "w", encoding="utf-8") as fh:
            fh.write(
                "class SplashScreen {\n"
                "  void init() {\n"
                "    if (const bool.fromEnvironment('HILLCLIMB_HOLD')) return;\n"
                "    Future.delayed(Duration(seconds: 1), () => Navigator.pushReplacement(ctx, r));\n"
                "  }\n"
                "}\n"
            )
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            hc.cmd_preflight(hc.argparse.Namespace(target=splash_file, strict=False))
        self.assertNotIn("transient-screen", buf2.getvalue())

    def test_detect_duplicate_dark_theme_ignores_chrome_and_detects_real_dark(self):
        if not hc._has_pillow():
            self.skipTest("Pillow not installed")
        from PIL import Image, ImageDraw
        light_p = os.path.join(self.tmp, "light.png")
        dark_fake_p = os.path.join(self.tmp, "dark_fake.png")
        dark_real_p = os.path.join(self.tmp, "dark_real.png")

        # Same light interior, different status bar + right-edge system handle
        im_l = Image.new("RGB", (200, 400), (248, 249, 250))
        im_df = Image.new("RGB", (200, 400), (248, 249, 250))
        ImageDraw.Draw(im_df).rectangle([0, 0, 200, 30], fill=(10, 10, 10))
        ImageDraw.Draw(im_df).rectangle([188, 120, 200, 220], fill=(15, 15, 15))
        im_l.save(light_p)
        im_df.save(dark_fake_p)

        is_dup, sim = hc._detect_duplicate_dark_theme(light_p, dark_fake_p)
        self.assertTrue(is_dup)
        self.assertGreaterEqual(sim, 0.99)

        # Genuine dark theme interior
        im_dr = Image.new("RGB", (200, 400), (18, 22, 26))
        im_dr.save(dark_real_p)
        is_dup2, sim2 = hc._detect_duplicate_dark_theme(light_p, dark_real_p)
        self.assertFalse(is_dup2)
        self.assertLess(sim2, 0.50)

    def test_switch_app_theme_prefers_vm_extension_and_falls_back_to_uimode(self):
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        # Case 1: VM extension registered -> switches in-app without calling uimode
        with mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_screencap", return_value=b""), \
             mock.patch.object(hc, "_vm_service_call_extension", return_value=True) as mock_vm, \
             mock.patch.object(hc.time, "sleep", return_value=None):
            src = hc._switch_app_theme("device-1", "dark", vm_base="http://127.0.0.1:9999/tok/")
        self.assertEqual(src, "vm-extension")
        mock_vm.assert_called_once_with("http://127.0.0.1:9999/tok/", "ext.hillclimb.setTheme", {"mode": "dark"})
        self.assertEqual(adb_calls, [])

        # Case 2: Extension not registered (new project without the 5 lines) -> graceful fallback to uimode
        with mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_screencap", return_value=b""), \
             mock.patch.object(hc, "_vm_service_call_extension", return_value=False), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            src2 = hc._switch_app_theme("device-1", "dark", vm_base="http://127.0.0.1:9999/tok/")
        self.assertEqual(src2, "uimode")
        self.assertIn(["shell", "cmd", "uimode", "night", "yes"], adb_calls)

    def test_wait_for_theme_change_and_settle_waits_for_repaint_and_animation(self):
        light = png_bytes((240, 240, 240))
        mid = png_bytes((120, 120, 120))
        dark = png_bytes((20, 20, 20))
        pre_fp = hc._content_fingerprint(light)
        # Slow device: still light -> mid transition -> dark -> dark (settled)
        seq = iter([light, light, mid, dark, dark])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(seq)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            changed, settled = hc._wait_for_theme_change_and_settle(
                "dev", pre_fp, min_wait=0.0, max_wait=5.0, interval=0.01
            )
        self.assertTrue(changed)
        self.assertEqual(settled, dark)

    def test_wait_for_theme_change_and_settle_returns_false_on_timeout_without_change(self):
        light = png_bytes((240, 240, 240))
        pre_fp = hc._content_fingerprint(light)
        clock = [0.0]

        def fake_monotonic():
            clock[0] += 0.5
            return clock[0]

        with mock.patch.object(hc, "_adb_screencap", return_value=light), \
             mock.patch.object(hc.time, "monotonic", side_effect=fake_monotonic), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            changed, settled = hc._wait_for_theme_change_and_settle(
                "dev", pre_fp, min_wait=0.0, max_wait=1.0, interval=0.01
            )
        self.assertFalse(changed)
        self.assertEqual(settled, light)

    def test_switch_app_theme_waits_adaptively_when_screencap_present(self):
        light = png_bytes((240, 240, 240))
        dark = png_bytes((20, 20, 20))
        seq = iter([light, light, dark, dark])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(seq)) as mock_cap, \
             mock.patch.object(hc, "_vm_service_call_extension", return_value=True), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            src = hc._switch_app_theme("device-1", "dark", vm_base="http://127.0.0.1:9999/tok/")
        self.assertEqual(src, "vm-extension")
        # 1 pre-switch + 1 still-light + 2 matching dark frames
        self.assertEqual(mock_cap.call_count, 4)

    def test_preflight_flags_missing_theme_hook_only_until_registered(self):
        app_dir = os.path.join(self.tmp, "app_pkg")
        os.makedirs(app_dir, exist_ok=True)
        app_file = os.path.join(app_dir, "my_app.dart")
        # Single-theme, single-language app -> passes silently with 0 hook warnings
        with open(app_file, "w", encoding="utf-8") as fh:
            fh.write("Widget build(c) => MaterialApp(debugShowCheckedModeBanner: false, theme: t1, home: h);\n")
        buf0 = io.StringIO()
        with redirect_stdout(buf0):
            hc.cmd_preflight(hc.argparse.Namespace(target=app_dir, strict=False))
        self.assertNotIn("missing-theme-hook", buf0.getvalue())
        self.assertNotIn("missing-locale-hook", buf0.getvalue())

        # App supporting both darkTheme and supportedLocales -> flags both hooks
        with open(app_file, "w", encoding="utf-8") as fh:
            fh.write(
                "Widget build(c) => MaterialApp(debugShowCheckedModeBanner: false, "
                "theme: t1, darkTheme: t2, supportedLocales: locs, home: h);\n"
            )
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_preflight(hc.argparse.Namespace(target=app_dir, strict=False))
        self.assertIn("missing-theme-hook", buf.getvalue())
        self.assertIn("missing-locale-hook", buf.getvalue())

        # Adding standalone additive debug file silences both warnings
        with open(os.path.join(app_dir, "hillclimb_debug_extensions.dart"), "w", encoding="utf-8") as fh:
            fh.write(
                "void reg() {\n"
                "  registerExtension('ext.hillclimb.setTheme', (_, p) async => r);\n"
                "  registerExtension('ext.hillclimb.setLocale', (_, p) async => r);\n"
                "}\n"
            )
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            hc.cmd_preflight(hc.argparse.Namespace(target=app_dir, strict=False))
        self.assertNotIn("missing-theme-hook", buf2.getvalue())
        self.assertNotIn("missing-locale-hook", buf2.getvalue())

    def test_parse_locales_and_switch_app_locale(self):
        self.assertEqual(hc.parse_locales("en, ar, EN"), ["en", "ar"])
        self.assertEqual(hc.parse_locales(None, {"locales": ["ar", "en"]}), ["ar", "en"])
        self.assertEqual(hc.parse_locales(None, {}), [])

        with mock.patch.object(hc, "_vm_service_call_extension", return_value=True) as mock_vm, \
             mock.patch.object(hc.time, "sleep", return_value=None):
            res = hc._switch_app_locale("device-1", "ar", vm_base="http://127.0.0.1:9999/tok/")
        self.assertEqual(res, "vm-extension")
        mock_vm.assert_called_once_with("http://127.0.0.1:9999/tok/", "ext.hillclimb.setLocale", {"code": "ar"})

        with mock.patch.object(hc, "_vm_service_call_extension", return_value=False):
            res2 = hc._switch_app_locale("device-1", "ar", vm_base="http://127.0.0.1:9999/tok/")
        self.assertIsNone(res2)

    def test_pre_tap_nested_dialog_and_destructive_safety_guard(self):
        hc.cmd_plan(hc.argparse.Namespace(
            run_dir=self.run, screen="Home", criteria="clarity,layout", rounds=2, themes="light", locales=None,
        ))
        # Destructive label with --reset none must be blocked
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            hc.cmd_state(hc.argparse.Namespace(
                run_dir=self.run, action="add", name="bad-delete", pick=None,
                tap="Delete CV", tap_id=None, tap_rel=None, reset="none",
                scroll_before=0, wait_ms=500, pre_tap=["More Options"], fill=None, hide_keyboard=False,
            ))

        # Destructive label with --reset back:2 is allowed and records pre_tap
        with redirect_stdout(io.StringIO()):
            hc.cmd_state(hc.argparse.Namespace(
                run_dir=self.run, action="add", name="delete-cv-dialog", pick=None,
                tap="Delete CV", tap_id=None, tap_rel=None, reset="back:2",
                scroll_before=0, wait_ms=500, pre_tap=["More Options"], fill=None, hide_keyboard=False,
            ))
        cfg = hc.load(os.path.join(self.run, "config.json"))
        self.assertEqual(len(cfg["states"]), 1)
        self.assertEqual(cfg["states"][0]["pre_tap"][0]["tap"], "More Options")
        self.assertEqual(cfg["states"][0]["reset"], "back:2")

        # Verify runtime execution order: tap More Options -> tap Delete CV -> 2x BACK
        xml_base = (
            "<hierarchy><node class='android.widget.Button' content-desc='More Options' "
            "clickable='true' enabled='true' bounds='[800,1500][960,1660]' /></hierarchy>"
        )
        xml_sheet = (
            "<hierarchy><node class='android.widget.Button' content-desc='Delete CV' "
            "clickable='true' enabled='true' bounds='[100,1900][500,2020]' /></hierarchy>"
        )
        xml_seq = iter([xml_base, xml_sheet])
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        taken = []
        with redirect_stdout(io.StringIO()), \
             mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_dump_ui_xml", side_effect=lambda dev=None: next(xml_seq)), \
             mock.patch.object(hc, "_adb_screencap", return_value=png_bytes((20, 30, 40))), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(
                cfg["states"], "device-1", "light", "light", theme_dir, 1080, 2340, None, taken,
            )

        self.assertEqual(len(taken), 1)
        self.assertEqual(adb_calls[0], ["shell", "input", "tap", "880", "1580"])
        self.assertEqual(adb_calls[1], ["shell", "input", "tap", "300", "1960"])
        self.assertEqual(adb_calls.count(["shell", "input", "keyevent", "4"]), 2)


class M14CaptureReliabilityFixes(Fixture):
    def test_rtl_coordinate_mirroring_and_multi_locale_pipe_labels(self):
        # Multi-locale `|` label matching in EN and AR
        items_ar = [
            {"content_desc": "حفظ", "text": "", "center": [950, 2100], "resource_id": ""},
        ]
        items_en = [
            {"content_desc": "Save", "text": "", "center": [130, 2100], "resource_id": ""},
        ]
        self.assertEqual(hc._find_node_coords(items_ar, "label", "Save|حفظ"), [950, 2100])
        self.assertEqual(hc._find_node_coords(items_en, "label", "Save|حفظ"), [130, 2100])

        # LTR-registered rel coordinate mirrors X in RTL ('ar') and stays unchanged in LTR ('en')
        st_ltr = {"tap_type": "rel", "tap": "0.9,0.1", "tap_rel": [0.9, 0.1]}
        self.assertEqual(hc._resolve_state_tap(st_ltr, "dev", 1000, 2000, [None], current_locale="en"), [900, 200])
        self.assertEqual(hc._resolve_state_tap(st_ltr, "dev", 1000, 2000, [None], current_locale="ar"), [100, 200])

        # RTL-registered rel coordinate mirrors X in LTR ('en') and stays unchanged in RTL ('ar')
        st_rtl = {"tap_type": "rel", "tap": "0.1,0.1", "tap_rel": [0.1, 0.1], "rtl": True}
        self.assertEqual(hc._resolve_state_tap(st_rtl, "dev", 1000, 2000, [None], current_locale="ar"), [100, 200])
        self.assertEqual(hc._resolve_state_tap(st_rtl, "dev", 1000, 2000, [None], current_locale="en"), [900, 200])

    def test_parse_tap_and_fill_spec_strip_rel_prefix(self):
        pt = hc._parse_tap_spec("rel:0.8981,0.0962", None)
        self.assertEqual(pt["tap_type"], "rel")
        self.assertEqual(pt["tap_rel"], [0.8981, 0.0962])

        fl = hc._parse_fill_spec("rel:0.5,0.4=Ahmed Test", None)
        self.assertEqual(fl["tap_type"], "rel")
        self.assertEqual(fl["tap_rel"], [0.5, 0.4])
        self.assertEqual(fl["text"], "Ahmed Test")

    def test_wait_until_settled_stops_when_two_frames_match(self):
        frame_anim1 = png_bytes((10, 10, 10))
        frame_anim2 = png_bytes((20, 20, 20))
        frame_final = png_bytes((30, 30, 30))
        seq = iter([frame_anim1, frame_anim2, frame_final, frame_final])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(seq)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            settled = hc._wait_until_settled("dev", min_wait=0.0, max_wait=5.0, interval=0.01)
        self.assertEqual(settled, frame_final)

    def test_back_n_stops_early_when_base_fingerprint_matches(self):
        base_png = png_bytes((10, 10, 10))
        dialog_png = png_bytes((90, 20, 20))
        base_fp = hc._content_fingerprint(base_png)

        # Open dialog (2 identical settled frames), then after 1st BACK already back at base_png
        cap_seq = iter([dialog_png, dialog_png, base_png, base_png, base_png])
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        taken = []
        states = [{"name": "delete-dialog", "tap_type": "rel", "tap": "0.5,0.5", "tap_rel": [0.5, 0.5], "reset": "back:2"}]
        with redirect_stdout(io.StringIO()), \
             mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(cap_seq)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(states, "dev", "light", "light", theme_dir, 1080, 2340, base_fp, taken)

        self.assertEqual(len(taken), 1)
        self.assertEqual(adb_calls.count(["shell", "input", "keyevent", "4"]), 1)

    def test_state_unchanged_retries_once_and_skips_fake_capture(self):
        base_png = png_bytes((10, 10, 10))
        base_fp = hc._content_fingerprint(base_png)
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        taken = []
        states = [{"name": "stuck-sheet", "tap_type": "rel", "tap": "0.5,0.5", "tap_rel": [0.5, 0.5], "reset": "back"}]
        err_buf = io.StringIO()
        with redirect_stdout(io.StringIO()), \
             mock.patch.object(hc.sys, "stderr", err_buf), \
             mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_screencap", return_value=base_png), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(states, "dev", "light", "light", theme_dir, 1080, 2340, base_fp, taken)

        # Must retry tap once (2 taps total) and skip saving fake base screenshot
        self.assertEqual(adb_calls.count(["shell", "input", "tap", "540", "1170"]), 2)
        self.assertEqual(len(taken), 0)
        self.assertIn("screen unchanged after tap", err_buf.getvalue())

    def test_abort_remaining_states_when_reset_fails_to_return_to_base(self):
        base_png = png_bytes((10, 10, 10))
        sheet_png = png_bytes((50, 50, 50))
        wrong_screen_png = png_bytes((120, 40, 80))
        base_fp = hc._content_fingerprint(base_png)

        # State 1 opens (sheet_png x2), then after reset lands on wrong_screen_png x2 -> must abort before State 2!
        cap_seq = iter([sheet_png, sheet_png, wrong_screen_png, wrong_screen_png])
        adb_calls = []

        def fake_adb(args, dev=None):
            adb_calls.append(list(args))
            return mock.Mock(returncode=0, stdout=b"", stderr=b"")

        theme_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(theme_dir, exist_ok=True)
        taken = []
        states = [
            {"name": "first-sheet", "tap_type": "rel", "tap": "0.2,0.2", "tap_rel": [0.2, 0.2], "reset": "back"},
            {"name": "second-sheet", "tap_type": "rel", "tap": "0.8,0.8", "tap_rel": [0.8, 0.8], "reset": "back"},
        ]
        err_buf = io.StringIO()
        with redirect_stdout(io.StringIO()), \
             mock.patch.object(hc.sys, "stderr", err_buf), \
             mock.patch.object(hc, "adb", side_effect=fake_adb), \
             mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(cap_seq)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc._capture_interactive_states(states, "dev", "light", "light", theme_dir, 1080, 2340, base_fp, taken)

        self.assertEqual(len(taken), 1)
        self.assertEqual(taken[0][2], "state-first-sheet")
        self.assertNotIn(["shell", "input", "tap", "864", "1872"], adb_calls)
        self.assertIn("aborting remaining states", err_buf.getvalue())


class TestSubagentAndNavModes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hc-subnav-")
        self.run = os.path.join(self.tmp, "run")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_plan_stores_reviewer_subagent_and_return_modes(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_plan(hc.argparse.Namespace(
                run_dir=self.run, screen="Checkout", criteria="clarity,layout",
                rounds=4, themes="light", locales="ar",
                reviewer_mode="subagent", subagent_model="pro",
                return_mode="auto", route="/checkout", base_tab="0",
            ))
        cfg = hc.load(os.path.join(self.run, "config.json"))
        self.assertEqual(cfg["reviewer_mode"], "subagent")
        self.assertEqual(cfg["subagent_model"], "pro")
        self.assertEqual(cfg["return_mode"], "auto")
        self.assertEqual(cfg["route"], "/checkout")
        self.assertEqual(cfg["base_tab"], "0")
        self.assertIn("reviewer : subagent (model: pro)", buf.getvalue())
        self.assertIn("return   : auto (route: /checkout)", buf.getvalue())

    def test_nav_add_list_remove_clear_and_auto_fallback(self):
        with redirect_stdout(io.StringIO()):
            hc.cmd_plan(hc.argparse.Namespace(
                run_dir=self.run, screen="Details", criteria="clarity",
                rounds=4, themes="light", locales=None,
                reviewer_mode="manual", subagent_model=None,
                return_mode="auto", route="/details", base_tab="Overview|نظرة عامة",
            ))
            hc.cmd_nav(hc.argparse.Namespace(
                run_dir=self.run, action="add", index=None,
                tap="Open|فتح", tap_rel=None, back=False, scroll_up=False, scroll_down=False, wait_ms=400,
            ))
            hc.cmd_nav(hc.argparse.Namespace(
                run_dir=self.run, action="add", index=None,
                tap=None, tap_rel="0.5,0.2", back=False, scroll_up=False, scroll_down=False, wait_ms=300,
            ))
        cfg = hc.load(os.path.join(self.run, "config.json"))
        self.assertEqual(len(cfg["nav_steps"]), 2)

        # auto mode: tries hook first; when hook returns False, falls back to nav_steps replay
        out = io.StringIO()
        with redirect_stdout(out), \
             mock.patch.object(hc, "_pick_single_device", return_value="emulator-5554"), \
             mock.patch.object(hc, "_discover_vm_service", return_value=(None, None)), \
             mock.patch.object(hc, "_replay_nav_steps", return_value=True) as mock_replay, \
             mock.patch.object(hc, "_cleanup_vm_forward", return_value=None):
            hc.cmd_nav(hc.argparse.Namespace(
                run_dir=self.run, action="run", return_mode="auto",
                after_restart=True, emu=True, device=False,
            ))
        mock_replay.assert_called_once()
        self.assertIn("returned to screen via 2 nav_steps", out.getvalue())

        # hook succeeds -> does not call _replay_nav_steps
        out2 = io.StringIO()
        with redirect_stdout(out2), \
             mock.patch.object(hc, "_pick_single_device", return_value="emulator-5554"), \
             mock.patch.object(hc, "_discover_vm_service", return_value=("http://127.0.0.1:9999/", "9999")), \
             mock.patch.object(hc, "_vm_service_reset_view", return_value=True) as mock_reset, \
             mock.patch.object(hc, "_replay_nav_steps", return_value=True) as mock_replay2, \
             mock.patch.object(hc, "_cleanup_vm_forward", return_value=None), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc.cmd_nav(hc.argparse.Namespace(
                run_dir=self.run, action="run", return_mode="auto",
                after_restart=False, emu=True, device=False,
            ))
        mock_reset.assert_called_once()
        mock_replay2.assert_not_called()
        self.assertIn("ext.hillclimb.resetView", out2.getvalue())

        # remove + clear
        with redirect_stdout(io.StringIO()):
            hc.cmd_nav(hc.argparse.Namespace(run_dir=self.run, action="remove", index="1"))
        self.assertEqual(len(hc.load(os.path.join(self.run, "config.json"))["nav_steps"]), 1)
        with redirect_stdout(io.StringIO()):
            hc.cmd_nav(hc.argparse.Namespace(run_dir=self.run, action="clear"))
        self.assertEqual(hc.load(os.path.join(self.run, "config.json"))["nav_steps"], [])

    def test_reload_calls_vm_reload_and_nav_run(self):
        with redirect_stdout(io.StringIO()):
            hc.cmd_plan(hc.argparse.Namespace(
                run_dir=self.run, screen="Home", criteria="clarity",
                rounds=4, themes="light", locales=None,
                reviewer_mode="subagent", subagent_model="flash",
                return_mode="hook", route="/home", base_tab="0",
                reload_method="dds", vm_service_uri="http://127.0.0.1:9999/",
            ))
        out = io.StringIO()
        with redirect_stdout(out), \
             mock.patch.object(hc, "_pick_single_device", return_value="emulator-5554"), \
             mock.patch.object(hc, "_discover_vm_service", return_value=("http://127.0.0.1:9999/", "9999")), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")) as mock_reload, \
             mock.patch.object(hc, "cmd_nav") as mock_nav, \
             mock.patch.object(hc, "_cleanup_vm_forward", return_value=None), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            hc.cmd_reload(hc.argparse.Namespace(
                run_dir=self.run, restart=False, no_return=False,
                return_mode=None, emu=True, device=False,
            ))
        mock_reload.assert_called_once()
        mock_nav.assert_called_once()
        self.assertIn("triggered Hot Reload + host recompile via DDS", out.getvalue())

    def test_format_subagent_action_compare_and_score(self):
        txt_score = hc._format_subagent_action(self.run, "0", False, "pro")
        self.assertIn("subagent_model : pro", txt_score)
        self.assertIn("images_dir", txt_score)
        self.assertIn("isolation_rule", txt_score)
        txt_cmp = hc._format_subagent_action(self.run, "1", True, "flash")
        self.assertIn("subagent_model : flash", txt_cmp)
        self.assertIn("folder_A", txt_cmp)
        self.assertIn("folder_B", txt_cmp)
        self.assertIn("--compare", txt_cmp)


# ---------- M15: 3.9-3.11 import safety, explicit Pillow requirement, api mode, golden staging ----------

def _fstring_backslash_offenders(path):
    """(line, expression) for every f-string replacement field that contains a backslash.

    A backslash inside an f-string expression is a SyntaxError before Python 3.12 (PEP 701), which
    would make the whole module unimportable on the 3.9-3.11 the README promises.
    """
    offenders = []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if "f\"" not in line and "f'" not in line:
            continue
        for match in re.finditer(r'''(?<![A-Za-z0-9_])(?:[fF][rR]?|[rR][fF])(["'])''', line):
            quote = match.group(1)
            i, depth = match.end(), 0
            while i < len(line):
                ch = line[i]
                if ch == "\\":
                    i += 2
                    continue
                if ch == "{":
                    if line[i:i + 2] == "{{":
                        i += 2
                        continue
                    depth += 1
                elif ch == "}":
                    if depth == 0 and line[i:i + 2] == "}}":
                        i += 2
                        continue
                    if depth:
                        depth -= 1
                elif ch == quote and depth == 0:
                    break
                i += 1
            body = line[match.end():i]
            k = 0
            while k < len(body):
                if body[k] != "{" or body[k:k + 2] == "{{":
                    k += 1 if body[k] != "{" else 2
                    continue
                d, m = 1, k + 1
                while m < len(body) and d:
                    if body[m] == "\\":
                        m += 2
                        continue
                    if body[m] == "{":
                        d += 1
                    elif body[m] == "}":
                        d -= 1
                    m += 1
                expr = body[k + 1:m - 1]
                if "\\" in expr:
                    offenders.append((lineno, expr.strip()))
                k = m
    return offenders


class M15ImportSafetyAndExplicitRequirements(Fixture):
    def test_no_backslash_inside_an_fstring_expression(self):
        offenders = _fstring_backslash_offenders(os.path.join(ROOT, "scripts", "hillclimb.py"))
        self.assertEqual(offenders, [], f"PEP 701-only f-string (breaks import below 3.12): {offenders}")

    def test_multistep_hint_still_prints_the_state_add_command(self):
        xml_path = self.write("register.xml", MULTISTEP_FORM_XML)
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_discover(hc.argparse.Namespace(run_dir=self.run, xml_file=xml_path, all=False, limit=25))
        out = buf.getvalue()
        self.assertIn('add "step-2" --pick 3', out)
        self.assertIn('--fill "#1=sample1"', out)
        self.assertIn("--hide-keyboard --reset back", out)

    def _capture(self, err, caps=None):
        out_dir = os.path.join(self.run, "shots", "0")
        os.makedirs(out_dir, exist_ok=True)
        with mock.patch.object(hc.shutil, "which", return_value="/usr/bin/adb"), \
             mock.patch.object(hc, "_adb_devices", return_value=["emulator-5554"]), \
             mock.patch.object(hc, "_capture_for_device", return_value=None), \
             mock.patch.object(hc.sys, "stderr", err), \
             redirect_stdout(io.StringIO()):
            hc.cmd_shots(hc.argparse.Namespace(
                run_dir=self.run, label="0", both=False, emu=False, device=False,
                scroll="1", resume=False, stitch=False, themes=None, locales=None,
                keep_duplicate_dark=False,
            ))

    def test_scroll_capture_says_plainly_when_pillow_is_missing(self):
        err = io.StringIO()
        with mock.patch.object(hc, "_has_pillow", return_value=False):
            self._capture(err)
        msg = err.getvalue()
        self.assertIn("APPROXIMATE_SCROLL", msg)
        self.assertIn("Pillow", msg)
        self.assertIn("exact", msg)

    def test_no_approximate_warning_when_pillow_is_present(self):
        err = io.StringIO()
        with mock.patch.object(hc, "_has_pillow", return_value=True):
            self._capture(err)
        self.assertNotIn("APPROXIMATE_SCROLL", err.getvalue())

    def test_plan_names_pillow_readiness(self):
        buf = io.StringIO()
        with mock.patch.object(hc, "_pillow_version", return_value=None), redirect_stdout(buf):
            hc.cmd_plan(hc.argparse.Namespace(
                run_dir=os.path.join(self.tmp, "run-nopil"), screen="Checkout", criteria="clarity",
                rounds=2, themes="light",
            ))
        self.assertIn("APPROXIMATE", buf.getvalue())
        buf = io.StringIO()
        with mock.patch.object(hc, "_pillow_version", return_value="11.0.0"), redirect_stdout(buf):
            hc.cmd_plan(hc.argparse.Namespace(
                run_dir=os.path.join(self.tmp, "run-pil"), screen="Checkout", criteria="clarity",
                rounds=2, themes="light",
            ))
        self.assertIn("11.0.0 (exact 0px-overlap scroll capture)", buf.getvalue())


class ApiModeInference(unittest.TestCase):
    """reviewer_mode=api must pick a provider or stop; it may never quietly do nothing."""

    def env(self, **values):
        base = {"GEMINI_API_KEY": "", "OPENAI_API_KEY": "", "OPENROUTER_API_KEY": ""}
        base.update(values)
        return mock.patch.dict(os.environ, base)

    def test_provider_inferred_from_the_only_key_present(self):
        with self.env(OPENAI_API_KEY="sk-test"):
            self.assertEqual(hc._detect_api_providers(), [("openai", "OPENAI_API_KEY")])
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(hc._resolve_api_provider(None), "openai")
            self.assertIn("using openai (OPENAI_API_KEY)", buf.getvalue())

    def test_several_keys_picks_one_and_says_so(self):
        with self.env(GEMINI_API_KEY="g", OPENROUTER_API_KEY="o"):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(hc._resolve_api_provider(None), "gemini")
            self.assertIn("several keys are set", buf.getvalue())
            self.assertIn("GEMINI_API_KEY, OPENROUTER_API_KEY", buf.getvalue())

    def test_explicit_api_beats_the_environment(self):
        with self.env(GEMINI_API_KEY="g"):
            self.assertEqual(hc._resolve_api_provider("openrouter"), "openrouter")

    def test_no_key_and_no_api_stops_with_a_clear_message(self):
        with self.env():
            err = io.StringIO()
            with mock.patch.object(hc.sys, "stderr", err), self.assertRaises(SystemExit):
                hc._resolve_api_provider(None)
        msg = err.getvalue()
        self.assertIn("reviewer_mode=api", msg)
        self.assertIn("GEMINI_API_KEY", msg)
        self.assertIn("--api gemini|openai|openrouter", msg)


class ApiModeRun(Fixture):
    def test_api_mode_calls_the_judge_instead_of_asking_for_a_paste(self):
        make_shots(self.run, "0")
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "g", "OPENAI_API_KEY": "",
                                         "OPENROUTER_API_KEY": ""}), \
             mock.patch.object(hc, "_call_vision_api", return_value=score_reply()) as judge:
            code, out = run_cli("start", self.run, "--golden", "--reviewer-mode", "api")
        self.assertEqual(code, 0, out)
        judge.assert_called_once()
        self.assertEqual(judge.call_args[0][0], "gemini")
        self.assertTrue(self.exists("rounds", "0", "api-reply.txt"))
        self.assertNotIn("ACTION REQUIRED", out)

    def test_api_mode_without_a_key_fails_before_judging(self):
        make_shots(self.run, "0")
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "", "OPENAI_API_KEY": "",
                                          "OPENROUTER_API_KEY": ""}), \
             mock.patch.object(hc, "_call_vision_api") as judge, \
             mock.patch.object(hc.sys, "stderr", err):
            code, _ = run_cli("start", self.run, "--golden", "--reviewer-mode", "api")
        self.assertNotEqual(code, 0)
        judge.assert_not_called()
        self.assertIn("reviewer_mode=api", err.getvalue())

    def test_api_mode_compare_round_uses_the_inferred_provider(self):
        make_shots(self.run, "0")
        run_cli("start", self.run, "--golden")
        run_cli("finish", self.run, "0", self.write("r0.txt", score_reply("clarity,layout", 6)))
        make_shots(self.run, "1", rgb=(10, 20, 30))
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "", "OPENAI_API_KEY": "sk-test",
                                          "OPENROUTER_API_KEY": ""}), \
             mock.patch.object(hc, "_call_vision_api", return_value=compare_reply("A")) as judge:
            code, out = run_cli("start", self.run, "--golden", "--reviewer-mode", "api")
        self.assertEqual(code, 0, out)
        judge.assert_called_once()
        self.assertEqual(judge.call_args[0][0], "openai")
        self.assertTrue(self.exists("rounds", "1", "api-compare-reply.txt"))


class GoldenStaging(Fixture):
    def test_theme_comes_from_a_folder_then_the_file_name(self):
        self.assertEqual(hc._golden_theme_for("dark/screen.png"), "dark")
        self.assertEqual(hc._golden_theme_for("shots/light/home.png"), "light")
        self.assertEqual(hc._golden_theme_for("settings-dark.png"), "dark")
        self.assertEqual(hc._golden_theme_for("settings_light.png"), "light")
        self.assertEqual(hc._golden_theme_for("home.png"), "light")

    def test_golden_from_stages_into_shots_label_theme(self):
        src = os.path.join(self.tmp, "goldens")
        write_png(os.path.join(src, "settings-light.png"), rgb=(10, 10, 10))
        write_png(os.path.join(src, "settings-dark.png"), rgb=(200, 200, 200))
        staged = hc._stage_golden_images(src, os.path.join(self.run, "shots", "0"))
        self.assertEqual(len(staged), 2)
        self.assertTrue(os.path.exists(os.path.join(self.run, "shots", "0", "light", "settings-light.png")))
        self.assertTrue(os.path.exists(os.path.join(self.run, "shots", "0", "dark", "settings-dark.png")))

    def test_golden_from_dies_on_a_directory_without_images(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty, exist_ok=True)
        with self.assertRaises(SystemExit):
            hc._stage_golden_images(empty, os.path.join(self.run, "shots", "0"))

    def test_start_with_golden_from_needs_no_adb_and_judges_the_images(self):
        src = os.path.join(self.tmp, "goldens")
        write_png(os.path.join(src, "light", "screen.png"), rgb=(10, 10, 10))
        write_png(os.path.join(src, "dark", "screen.png"), rgb=(240, 240, 240))
        with mock.patch.object(hc.shutil, "which", return_value=None):
            code, out = run_cli("start", self.run, "--golden-from", src)
        self.assertEqual(code, 0, out)
        self.assertIn("staged 2 image(s)", out)
        self.assertIn("dark, light", out)
        self.assertTrue(self.exists("rounds", "0", "prompt.md"))
        self.assertTrue(self.exists("shots", "0", "light", "light_screen.png"))


# ---------- M14: repo-wide transient detection (timer and navigation in different files) & runtime hold ----------

SPLASH_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" text="Acme" bounds="[0,0][1080,2400]" class="android.view.View" />
</hierarchy>
"""

HOME_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" text="Home" bounds="[0,0][1080,2400]" class="android.view.View" />
  <node index="1" text="Profile" bounds="[0,2280][360,2400]" class="android.view.View" />
</hierarchy>
"""


class M14TransientRepoWide(Fixture):
    def dart(self, rel, text):
        path = os.path.join(self.tmp, "lib", rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def preflight(self, target=None):
        buf = io.StringIO()
        with redirect_stdout(buf):
            hc.cmd_preflight(hc.argparse.Namespace(
                target=target or os.path.join(self.tmp, "lib"), strict=False))
        return buf.getvalue()

    # ---- static, repo-wide ----

    def test_cubit_timer_links_to_widget_navigation(self):
        cubit = self.dart("features/splash/splash_cubit.dart",
                          "class SplashCubit {\n"
                          "  void startCountdown() {\n"
                          "    Timer(const Duration(seconds: 2), () {});\n"
                          "  }\n"
                          "}\n")
        screen = self.dart("features/splash/splash_screen.dart",
                           "class SplashScreen {\n"
                           "  void init(BuildContext context) {\n"
                           "    context.read<SplashCubit>().startCountdown();\n"
                           "  }\n"
                           "  void onState(SplashState state) {\n"
                           "    if (state is SplashDone) {\n"
                           "      context.go('/home');\n"
                           "    }\n"
                           "  }\n"
                           "}\n")
        out = self.preflight()
        self.assertIn("transient-screen", out)
        self.assertIn(f"{cubit}:3", out)        # the timer, in the cubit
        self.assertIn(f"{screen}:7", out)       # the navigation, in the widget
        self.assertIn("link:", out)
        self.assertIn("SplashCubit", out)

    def test_service_timer_links_through_a_called_method(self):
        service = self.dart("features/session/session_service.dart",
                            "class SessionService {\n"
                            "  void arm() {\n"
                            "    Future.delayed(const Duration(seconds: 1), _expire);\n"
                            "  }\n"
                            "}\n")
        screen = self.dart("features/session/session_screen.dart",
                           "class SessionScreen {\n"
                           "  void boot(SessionService service) {\n"
                           "    service.arm();\n"
                           "  }\n"
                           "  void _expire() {\n"
                           "    Navigator.pushReplacement(ctx, route);\n"
                           "  }\n"
                           "}\n")
        out = self.preflight()
        self.assertIn(f"{service}:3", out)
        self.assertIn(f"{screen}:6", out)
        self.assertIn("calls _expire()", out)

    def test_nested_timer_inside_a_private_method_is_located(self):
        flow = self.dart("features/otp/otp_flow.dart",
                         "class OtpFlow {\n"
                         "  void begin() {\n"
                         "    _startTimer();\n"
                         "  }\n"
                         "  void _startTimer() {\n"
                         "    Timer(const Duration(seconds: 5), () {});\n"
                         "  }\n"
                         "}\n")
        screen = self.dart("features/otp/otp_screen.dart",
                           "class OtpScreen {\n"
                           "  void init(OtpFlow flow) {\n"
                           "    flow.begin();\n"
                           "  }\n"
                           "  void done() {\n"
                           "    context.go('/home');\n"
                           "  }\n"
                           "}\n")
        out = self.preflight()
        self.assertIn(f"{flow}:6", out)
        self.assertIn(f"{screen}:6", out)

    def test_animation_completion_navigation_is_detected(self):
        path = self.dart("features/intro/intro_controller.dart",
                         "class IntroController {\n"
                         "  void run(AnimationController controller) {\n"
                         "    controller.addStatusListener((status) {\n"
                         "      if (status == AnimationStatus.completed) {\n"
                         "        Navigator.pushReplacementNamed(context, '/home');\n"
                         "      }\n"
                         "    });\n"
                         "  }\n"
                         "}\n")
        out = self.preflight()
        self.assertIn("transient-screen", out)
        self.assertIn(f"{path}:5", out)
        self.assertIn("AnimationStatus.completed", out)

    def test_post_frame_callback_and_then_are_detected(self):
        frame = self.dart("features/gate/gate_screen.dart",
                          "class GateScreen {\n"
                          "  void boot() {\n"
                          "    WidgetsBinding.instance.addPostFrameCallback((_) {\n"
                          "      Navigator.pushReplacementNamed(context, '/home');\n"
                          "    });\n"
                          "  }\n"
                          "}\n")
        loader = self.dart("features/gate/loader_screen.dart",
                           "class LoaderScreen {\n"
                           "  void start() {\n"
                           "    api.load().then((_) {\n"
                           "      context.go('/home');\n"
                           "    });\n"
                           "  }\n"
                           "}\n")
        out = self.preflight()
        self.assertIn(f"{frame}:3", out)
        self.assertIn("addPostFrameCallback", out)
        self.assertIn(f"{loader}:3", out)
        self.assertIn(".then", out)

    def test_awaited_delay_inside_a_mixin_is_detected(self):
        path = self.dart("features/auth/session_mixin.dart",
                         "mixin SessionMixin {\n"
                         "  Future<void> boot() async {\n"
                         "    await Future.delayed(const Duration(seconds: 3));\n"
                         "    context.go('/login');\n"
                         "  }\n"
                         "}\n")
        out = self.preflight()
        self.assertIn(f"{path}:3", out)
        self.assertIn("await Future.delayed", out)

    def test_a_timer_without_navigation_is_not_transient(self):
        self.dart("features/clock/clock_cubit.dart",
                  "class ClockCubit {\n"
                  "  void start() {\n"
                  "    Timer.periodic(const Duration(seconds: 1), (t) => emit(Now()));\n"
                  "  }\n"
                  "}\n")
        self.dart("features/clock/clock_screen.dart",
                  "class ClockScreen {\n"
                  "  void build(BuildContext context) {\n"
                  "    return Text('now');\n"
                  "  }\n"
                  "}\n")
        self.assertNotIn("transient-screen", self.preflight())

    def test_the_hold_guard_silences_the_linked_finding(self):
        self.dart("features/splash/splash_cubit.dart",
                  "class SplashCubit {\n"
                  "  void startCountdown() {\n"
                  "    Timer(const Duration(seconds: 2), () {});\n"
                  "  }\n"
                  "}\n")
        self.dart("features/splash/splash_screen.dart",
                  "class SplashScreen {\n"
                  "  void onState(SplashState state) {\n"
                  "    if (const bool.fromEnvironment('HILLCLIMB_HOLD')) return;\n"
                  "    context.go('/home');\n"
                  "  }\n"
                  "}\n")
        self.assertNotIn("transient-screen", self.preflight())

    # ---- runtime confirmation ----

    def test_runtime_check_flags_a_different_screen(self):
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        dumps = iter([SPLASH_XML, HOME_XML])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            verdict, info = hc._runtime_transient_check(
                "dev", base, dump_ui=lambda dev=None: (next(dumps), None))
        self.assertEqual(verdict, "different-screen")
        self.assertLess(info["text_overlap"], 0.5)

    def test_runtime_check_ignores_spinner_to_content(self):
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        # A running spinner blocks uiautomator, so there is no baseline hierarchy to compare against.
        dumps = iter([(None, "could not get idle state"), (HOME_XML, None)])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            verdict, info = hc._runtime_transient_check(
                "dev", base, dump_ui=lambda dev=None: next(dumps))
        self.assertEqual(verdict, "same-screen-change")
        self.assertIn("blocks uiautomator", info["reason"])

    def test_runtime_check_ignores_a_change_inside_one_widget_tree(self):
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            verdict, info = hc._runtime_transient_check(
                "dev", base, dump_ui=lambda dev=None: (HOME_XML, None))
        self.assertEqual(verdict, "same-screen-change")
        self.assertIn("widget tree", info["reason"])

    def test_runtime_check_is_quiet_when_the_frame_holds_still(self):
        base = png_bytes((240, 240, 240), w=64, h=128)
        frames = iter([base, base])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None):
            verdict, info = hc._runtime_transient_check("dev", base, dump_ui=lambda dev=None: (HOME_XML, None))
        self.assertEqual(verdict, "stable")

    def test_gate_holds_the_screen_and_the_hold_command_reverts_it(self):
        self.dart("features/splash/splash_cubit.dart",
                  "class SplashCubit {\n"
                  "  void startCountdown() {\n"
                  "    Timer(const Duration(seconds: 2), () {});\n"
                  "  }\n"
                  "}\n")
        screen = self.dart("features/splash/splash_screen.dart",
                           "class SplashScreen {\n"
                           "  void onState(SplashState state) {\n"
                           "    if (state is SplashDone) {\n"
                           "      context.go('/home');\n"
                           "    }\n"
                           "  }\n"
                           "}\n")
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        dumps = iter([SPLASH_XML, HOME_XML])
        shot = os.path.join(self.run, "shots", "0", "light", "screen.png")
        write_png(shot, rgb=(240, 240, 240))
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: (next(dumps), None)), \
             redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"), shot_path=shot,
                                   auto_hold=False)
        # the wrong screen never stays in the run
        self.assertFalse(os.path.exists(shot))

        guarded = open(screen, encoding="utf-8").read()
        self.assertIn("if (kDebugMode) return; // hillclimb: temporary hold", guarded)
        self.assertIn("import 'package:flutter/foundation.dart';", guarded)
        holds = self.load("transient_hold.json")
        self.assertEqual(len(holds), 1)
        self.assertEqual(holds[0]["nav"][1], 4)
        self.assertFalse(holds[0]["reverted"])

        code, out = run_cli("status", self.run)
        self.assertEqual(code, 0, out)
        self.assertIn("cleanup: 1 transient hold", out)

        code, out = run_cli("hold", self.run, "--revert")
        self.assertEqual(code, 0, out)
        reverted = open(screen, encoding="utf-8").read()
        self.assertNotIn("if (kDebugMode) return;", reverted)
        self.assertNotIn("foundation.dart", reverted)
        self.assertIn("context.go('/home');", reverted)
        self.assertTrue(self.load("transient_hold.json")[0]["reverted"])

    def test_gate_stops_instead_of_capturing_when_the_callback_is_unknown(self):
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        dumps = iter([SPLASH_XML, HOME_XML])
        buf = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: (next(dumps), None)), \
             redirect_stderr(buf):
            with self.assertRaises(SystemExit):
                hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"), auto_hold=False)
        self.assertIn("cannot be identified", buf.getvalue())
        self.assertFalse(self.exists("transient_hold.json"))


# ---------- M15: auto-hold loop (hold, reload, return, re-capture; pause when no line can be guarded) ----------

SPLASH_SCREEN_DART = """class SplashScreen {
  void onState(SplashState state) {
    if (state is SplashDone) {
      context.go('/home');
    }
  }
}
"""

SPLASH_CUBIT_DART = """class SplashCubit {
  void startCountdown() {
    Timer(const Duration(seconds: 2), () {});
  }
}
"""


class AutoHoldLoop(Fixture):
    """The loop the user asked for: no human step between 'the screen walked away' and 'capture the right one'."""

    def dart(self, rel, text):
        path = os.path.join(self.tmp, "lib", rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def plan(self, **extra):
        cfg = {
            "screen": "Splash", "criteria": ["clarity"], "rounds": 4, "themes": ["light"],
            "states": [], "settled": [], "created": hc.now(),
            "vm_service_uri": "http://127.0.0.1:9999/", "route": "/splash", "nav_steps": [],
            "reload_method": "dds", "return_mode": "hook",
        }
        cfg.update(extra)
        hc.dump(os.path.join(self.run, "config.json"), cfg)
        return cfg

    def shot(self, rgb=(240, 240, 240)):
        path = os.path.join(self.run, "shots", "0", "light", "screen.png")
        write_png(path, rgb=rgb)
        return path

    def test_the_loop_holds_the_screen_reloads_returns_and_recaptures(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        screen = self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        held = png_bytes((235, 235, 235), w=64, h=128)
        frames = iter([later, held])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None), (SPLASH_XML, None)])
        out = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_wait_until_settled", return_value=held), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")) as reloaded, \
             mock.patch.object(hc, "_vm_service_navigate", return_value=True) as navigated, \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(out):
            result = hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                        shot_path=self.shot())
        self.assertEqual(result["status"], "held")
        self.assertEqual(result["bytes"], held)
        # `hc reload` then `hc reload --restart`, in that order, and one trip back to the screen
        self.assertEqual(reloaded.call_count, 2)
        self.assertFalse(reloaded.call_args_list[0].kwargs["restart"])
        self.assertTrue(reloaded.call_args_list[1].kwargs["restart"])
        navigated.assert_called_once()
        printed = out.getvalue()
        self.assertIn("candidate 1/1", printed)
        self.assertIn("holds the screen", printed)
        self.assertIn("if (kDebugMode) return; // hillclimb: temporary hold", open(screen, encoding="utf-8").read())
        holds = self.load("transient_hold.json")
        self.assertEqual(len(holds), 1)
        self.assertFalse(holds[0]["reverted"])

    def test_a_candidate_that_still_navigates_is_reverted_and_the_next_one_wins(self):
        self.dart("features/gate/gate_cubit.dart",
                  "class GateCubit {\n"
                  "  void start() {\n"
                  "    Timer(const Duration(seconds: 2), () {});\n"
                  "  }\n"
                  "}\n")
        first = self.dart("features/gate/gate_alt.dart",
                          "class GateAlt {\n"
                          "  void onState(GateCubit cubit) {\n"
                          "    context.go('/b');\n"
                          "  }\n"
                          "}\n")
        second = self.dart("features/gate/gate_screen.dart",
                           "class GateScreen {\n"
                           "  void onState(GateCubit cubit) {\n"
                           "    context.go('/a');\n"
                           "  }\n"
                           "}\n")
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        held = png_bytes((235, 235, 235), w=64, h=128)
        frames = iter([later, held, held])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None),
                      (SPLASH_XML, None), (HOME_XML, None),
                      (SPLASH_XML, None)])
        baselines = iter([later, held])
        out = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_wait_until_settled", side_effect=lambda *a, **k: next(baselines)), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")), \
             mock.patch.object(hc, "_vm_service_navigate", return_value=True), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(out):
            result = hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                        shot_path=self.shot())
        self.assertEqual(result["status"], "held")
        printed = out.getvalue()
        self.assertIn("candidate 1/2", printed)
        self.assertIn("candidate 2/2", printed)
        self.assertIn("did not hold", printed)
        self.assertIn("reverted", printed)
        # exactly one guard is left across the two files: the candidate that actually held
        guards = sum(open(p, encoding="utf-8").read().count("if (kDebugMode) return;")
                     for p in (first, second))
        self.assertEqual(guards, 1)

    def test_no_safe_line_falls_back_to_pausing_the_isolate(self):
        arrowed = """class GateScreen {
  void start() =>
      Timer(const Duration(seconds: 2), () {});
  void go() =>
      context.go('/home');
}
"""
        screen = self.dart("features/gate/gate_screen.dart", arrowed)
        original = open(screen, encoding="utf-8").read()
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        paused_frame = png_bytes((250, 250, 250), w=64, h=128)
        frames = iter([later, paused_frame])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None)])
        out = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")), \
             mock.patch.object(hc, "_vm_service_navigate", return_value=True), \
             mock.patch.object(hc, "_pause_isolate", return_value=(True, "PauseInterrupted")) as paused, \
             mock.patch.object(hc, "_resume_isolate", return_value=True) as resumed, \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(out):
            result = hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                        shot_path=self.shot())
        self.assertEqual(result["status"], "paused")
        self.assertEqual(result["bytes"], paused_frame)
        paused.assert_called_once()
        resumed.assert_called_once()
        self.assertIn("no safe line", out.getvalue())
        self.assertIn("paused", out.getvalue())
        # nothing was edited in the source
        self.assertEqual(open(screen, encoding="utf-8").read(), original)

    def test_no_hook_and_no_nav_steps_wires_ext_hillclimb_navigate_once(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        with open(os.path.join(self.tmp, "pubspec.yaml"), "w", encoding="utf-8") as fh:
            fh.write("name: acme\n")
        main = self.dart("main.dart",
                         "import 'package:flutter/material.dart';\n"
                         "\n"
                         "void main() {\n"
                         "  runApp(const App());\n"
                         "}\n"
                         "\n"
                         "class App extends StatelessWidget {\n"
                         "  const App({super.key});\n"
                         "  @override\n"
                         "  Widget build(BuildContext context) {\n"
                         "    return MaterialApp(\n"
                         "      home: const SplashScreen(),\n"
                         "    );\n"
                         "  }\n"
                         "}\n")
        self.plan(route="", nav_steps=[], return_mode="auto")
        helper = os.path.join(self.tmp, hc.HOOK_HELPER_REL)
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        held = png_bytes((235, 235, 235), w=64, h=128)
        frames = iter([later, held])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None), (SPLASH_XML, None)])
        session = hc._AutoHoldSession(self.run)
        out = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_wait_until_settled", return_value=held), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")), \
             mock.patch.object(hc, "_vm_service_navigate", side_effect=[False, True]) as navigated, \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(out):
            result = hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                        shot_path=self.shot(), session=session)
        self.assertEqual(result["status"], "held")
        self.assertEqual(navigated.call_count, 2)
        self.assertTrue(os.path.exists(helper))
        hooked = open(helper, encoding="utf-8").read()
        self.assertIn("ext.hillclimb.navigate", hooked)
        self.assertIn("if (!kDebugMode || _hillclimbRegistered) return;", hooked)
        wired = open(main, encoding="utf-8").read()
        self.assertIn("import 'package:acme/app/hillclimb_debug_extensions.dart';", wired)
        self.assertIn("registerHillclimbDebugExtensions();", wired)
        self.assertIn("navigatorKey: hillclimbNavigatorKey,", wired)
        self.assertIn("wired ext.hillclimb.navigate", out.getvalue())

    def test_an_app_with_its_own_navigator_key_is_left_alone(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        main = self.dart("main.dart",
                         "void main() {\n"
                         "  runApp(const App());\n"
                         "}\n"
                         "\n"
                         "Widget build() {\n"
                         "  return MaterialApp(navigatorKey: appNavigatorKey, home: const SplashScreen());\n"
                         "}\n")
        original = open(main, encoding="utf-8").read()
        ok, detail = hc._wire_navigate_hook(self.run, os.path.join(self.tmp, "lib"))
        self.assertFalse(ok)
        self.assertIn("already sets navigatorKey: appNavigatorKey", detail)
        self.assertEqual(open(main, encoding="utf-8").read(), original)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, hc.HOOK_HELPER_REL)))

    def test_the_run_puts_every_file_back_and_leaves_no_guard_behind(self):
        cubit = self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        screen = self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        with open(os.path.join(self.tmp, "pubspec.yaml"), "w", encoding="utf-8") as fh:
            fh.write("name: acme\n")
        main = self.dart("main.dart",
                         "void main() {\n"
                         "  runApp(const App());\n"
                         "}\n"
                         "\n"
                         "Widget build() {\n"
                         "  return MaterialApp(home: const SplashScreen());\n"
                         "}\n")
        before = {p: open(p, encoding="utf-8").read() for p in (cubit, screen, main)}
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        held = png_bytes((235, 235, 235), w=64, h=128)
        frames = iter([later, held])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None), (SPLASH_XML, None)])
        session = hc._AutoHoldSession(self.run)
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_wait_until_settled", return_value=held), \
             mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")), \
             mock.patch.object(hc, "_vm_service_navigate", side_effect=[False, True]), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(io.StringIO()):
            hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                               shot_path=self.shot(), session=session)
            self.assertTrue(session.records)
            session.revert_all(verbose=False)
        for path, text in before.items():
            self.assertEqual(open(path, encoding="utf-8").read(), text, f"{path} was not put back")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, hc.HOOK_HELPER_REL)))
        holds = self.load("transient_hold.json")
        self.assertTrue(all(h["reverted"] for h in holds))

    def test_paused_mode_keeps_scrolling_and_pauses_only_around_each_shot(self):
        self.plan(themes=["light", "dark"])
        out_dir = os.path.join(self.run, "shots", "0")
        light_base = png_bytes((240, 240, 240), w=64, h=128)
        dark_base = png_bytes((30, 30, 30), w=64, h=128)
        light_page = png_bytes((200, 200, 200), w=64, h=128)
        dark_page = png_bytes((60, 60, 60), w=64, h=128)
        taken, stitched = [], []
        gates = iter([{"status": "paused", "bytes": light_base, "detail": "isolate paused"},
                      {"status": "stable"}])
        settled = iter([light_base, dark_base])
        paused_shots = iter([light_page, dark_page])
        with mock.patch.object(hc, "_adb_size", return_value=(1080, 2400)), \
             mock.patch.object(hc, "_discover_vm_service", return_value=("http://127.0.0.1:9/", None)), \
             mock.patch.object(hc, "_switch_app_theme", return_value="uimode"), \
             mock.patch.object(hc, "_wait_until_settled", side_effect=lambda *a, **k: next(settled)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", return_value=(None, "no dump")), \
             mock.patch.object(hc, "_adb_screencap", return_value=light_base), \
             mock.patch.object(hc, "_paused_screencap", side_effect=lambda *a, **k: (next(paused_shots), "paused")) \
                as paused_shot, \
             mock.patch.object(hc, "_transient_gate", side_effect=lambda *a, **k: next(gates)), \
             mock.patch.object(hc, "_auto_hold_cycle", return_value=(True, "hook")) as cycled, \
             mock.patch.object(hc, "_cleanup_vm_forward", return_value=None), \
             mock.patch.object(hc, "adb", return_value=None), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(io.StringIO()):
            hc._capture_for_device(
                self.run, "0", "dev", "", ["light", "dark"], "fixed", 1, False, False, False,
                out_dir, {}, os.path.join(out_dir, "scroll_state.json"), taken, stitched,
                states=[], cfg=self.load("config.json"), session=hc._AutoHoldSession(self.run),
            )
        light = os.path.join(out_dir, "light", "screen.png")
        dark = os.path.join(out_dir, "dark", "screen.png")
        self.assertEqual(open(light, "rb").read(), light_base)
        self.assertEqual(open(os.path.join(out_dir, "light", "screen-scroll-1.png"), "rb").read(), light_page)
        self.assertEqual(open(dark, "rb").read(), dark_base)
        self.assertEqual(open(os.path.join(out_dir, "dark", "screen-scroll-1.png"), "rb").read(), dark_page)
        # one paused shot per scroll page, and the app came back for the second theme
        self.assertEqual(paused_shot.call_count, 2)
        cycled.assert_called_once()

    def test_no_auto_hold_keeps_the_stop_and_the_steps(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        screen = self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None)])
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                   shot_path=self.shot(), auto_hold=False)
        self.assertIn("if (kDebugMode) return;", open(screen, encoding="utf-8").read())


    def test_paused_mode_takes_interactive_states_through_the_paused_shot(self):
        state_dir = os.path.join(self.run, "shots", "0", "light")
        os.makedirs(state_dir, exist_ok=True)
        base = png_bytes((240, 240, 240), w=64, h=128)
        opened = png_bytes((120, 120, 120), w=64, h=128)
        paused_shot = png_bytes((250, 250, 250), w=64, h=128)
        taken = []
        with mock.patch.object(hc, "_resolve_state_tap", return_value=(100, 200)), \
             mock.patch.object(hc, "_wait_until_settled", return_value=opened), \
             mock.patch.object(hc, "adb", return_value=None), \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(io.StringIO()):
            hc._capture_interactive_states(
                [{"name": "sheet", "tap": "Open", "reset": "back"}], "dev", "light", "light", state_dir,
                1080, 2400, hc._content_fingerprint(base), taken, shot=lambda: paused_shot,
            )
        saved = [p for p, _t, _s, _d in taken]
        self.assertTrue(saved, "the state was not captured")
        self.assertEqual(open(saved[0], "rb").read(), paused_shot)

    def test_the_reload_route_comes_from_the_run_dir_before_logcat(self):
        self.plan(vm_service_uri="")
        hc._remember_vm_service_uri(self.run, "http://127.0.0.1:4242/")
        out = io.StringIO()
        with mock.patch.object(hc, "_dds_reload_sources", return_value=(True, "s1.reloadSources")) as reloaded, \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stdout(out):
            ok, detail = hc._auto_hold_reload(self.run, "dev", self.load("config.json"),
                                              vm_base="http://127.0.0.1:9999/")
        self.assertTrue(ok, detail)
        self.assertEqual(reloaded.call_args_list[0].args[0], "http://127.0.0.1:4242/")
        self.assertIn("the run's saved URI", out.getvalue())

    def test_the_launch_line_writes_the_uri_where_the_skill_reads_it(self):
        line = hc._launch_command(self.run)
        self.assertIn("flutter run", line)
        self.assertIn(os.path.join(self.run, hc.VM_URI_FILE), line)

    def test_the_hook_drives_go_router_without_touching_the_app_widget(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        with open(os.path.join(self.tmp, "pubspec.yaml"), "w", encoding="utf-8") as fh:
            fh.write("name: acme\n")
        self.dart("router.dart", "final router = GoRouter(routes: []);\n")
        main = self.dart("main.dart",
                         "void main() {\n"
                         "  runApp(const App());\n"
                         "}\n"
                         "\n"
                         "Widget build() {\n"
                         "  return MaterialApp.router(routerConfig: router);\n"
                         "}\n")
        ok, detail = hc._wire_navigate_hook(self.run, os.path.join(self.tmp, "lib"))
        self.assertTrue(ok, detail)
        helper = open(os.path.join(self.tmp, hc.HOOK_HELPER_REL), encoding="utf-8").read()
        self.assertIn("router.go(params['route'] ?? '/')", helper)
        self.assertIn("import 'package:acme/router.dart';", helper)
        self.assertIn("drives router.go(route)", detail)
        self.assertNotIn("navigatorKey:", open(main, encoding="utf-8").read())

    def test_the_hook_drives_a_router_delegate_through_route_information(self):
        self.dart("features/splash/splash_cubit.dart", SPLASH_CUBIT_DART)
        self.dart("features/splash/splash_screen.dart", SPLASH_SCREEN_DART)
        self.dart("app_router.dart", "class AppRouterDelegate extends RouterDelegate<AppRoute> {}\n")
        self.dart("main.dart",
                  "void main() {\n"
                  "  runApp(const App());\n"
                  "}\n"
                  "\n"
                  "Widget build() {\n"
                  "  return MaterialApp.router(routerDelegate: AppRouterDelegate());\n"
                  "}\n")
        ok, detail = hc._wire_navigate_hook(self.run, os.path.join(self.tmp, "lib"))
        self.assertTrue(ok, detail)
        helper = open(os.path.join(self.tmp, hc.HOOK_HELPER_REL), encoding="utf-8").read()
        self.assertIn("routeInformationUpdated", helper)
        self.assertIn("setNewRoutePath", detail)

    def test_duration_seconds_parses_the_forms_the_framework_uses(self):
        self.assertAlmostEqual(hc._duration_seconds("Timer(const Duration(seconds: 2), () {})"), 2.0)
        self.assertAlmostEqual(hc._duration_seconds("Duration(milliseconds: 800)"), 0.8)
        self.assertAlmostEqual(hc._duration_seconds("Duration(minutes: 1, seconds: 30)"), 90.0)
        self.assertIsNone(hc._duration_seconds("Timer(period, () {})"))

    def test_a_short_timer_skips_the_pause_and_says_why(self):
        self.dart("features/gate/gate_screen.dart",
                  "class GateScreen {\n"
                  "  void start() =>\n"
                  "      Timer(const Duration(milliseconds: 800), () {});\n"
                  "  void go() =>\n"
                  "      context.go('/home');\n"
                  "}\n")
        self.plan()
        base = png_bytes((240, 240, 240), w=64, h=128)
        later = png_bytes((20, 20, 20), w=64, h=128)
        frames = iter([later])
        dumps = iter([(SPLASH_XML, None), (HOME_XML, None)])
        buf = io.StringIO()
        with mock.patch.object(hc, "_adb_screencap", side_effect=lambda dev=None: next(frames)), \
             mock.patch.object(hc, "_try_adb_dump_ui_xml", side_effect=lambda dev=None: next(dumps)), \
             mock.patch.object(hc, "_paused_screencap", return_value=(later, "paused")) as paused, \
             mock.patch.object(hc.time, "sleep", return_value=None), \
             redirect_stderr(buf):
            with self.assertRaises(SystemExit):
                hc._transient_gate(self.run, "dev", base, src=os.path.join(self.tmp, "lib"),
                                   shot_path=self.shot())
        printed = buf.getvalue()
        self.assertIn("lose the race", printed)
        self.assertIn("HILLCLIMB_HOLD", printed)
        paused.assert_not_called()


class IsolatePause(Fixture):
    """The pause path against a real local VM Service stand-in: the RPC goes over the HTTP interface."""

    def test_pause_and_resume_go_over_the_http_interface_and_wait_for_the_pause(self):
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import threading

        seen = []
        state = {"polls": 0}

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                method = self.path.split("?")[0].strip("/")
                seen.append(method)
                if method == "getVM":
                    body = {"jsonrpc": "2.0", "id": 1, "result": {"isolates": [
                        {"id": "isolates/7", "name": "main"}]}}
                elif method == "pause":
                    body = {"jsonrpc": "2.0", "id": 1, "result": {"type": "Success"}}
                elif method == "resume":
                    body = {"jsonrpc": "2.0", "id": 1, "result": {"type": "Success"}}
                elif method == "getIsolatePauseEvent":
                    state["polls"] += 1
                    # pause only enqueues the interrupt: the first poll still reports the old state
                    kind = "Resume" if state["polls"] == 1 else "PauseInterrupted"
                    body = {"jsonrpc": "2.0", "id": 1, "result": {"type": "Event", "kind": kind}}
                else:
                    body = {"jsonrpc": "2.0", "id": 1, "error": {"message": "unknown method"}}
                payload = json.dumps(body).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_address[1]}/"
        try:
            with mock.patch.object(hc.time, "sleep", return_value=None):
                ok, detail = hc._pause_isolate(base)
            self.assertTrue(ok, detail)
            self.assertEqual(detail, "PauseInterrupted")
            # the pause is only accepted once the isolate actually reports it
            self.assertEqual(seen, ["getVM", "pause", "getIsolatePauseEvent", "getIsolatePauseEvent"])
            with mock.patch.object(hc.time, "sleep", return_value=None):
                self.assertTrue(hc._resume_isolate(base))
            self.assertEqual(seen[-2:], ["getVM", "resume"])
        finally:
            server.shutdown()
            server.server_close()


# ---------- entry point ----------

if __name__ == "__main__":
    unittest.main(verbosity=2)


# ---------- frame-settle probe ----------

class FakeVmService:
    """A tiny stand-in for the Dart VM Service: getVM plus the two probe extensions."""

    def __init__(self, settled=True, waited=420, register=True):
        import http.server
        import socketserver
        import threading

        state = {"settled": settled, "waited": waited, "register": register}

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                path = self.path.split("?")[0]
                if path.endswith("/getVM"):
                    body = {"result": {"isolates": [{"id": "isolates/1"}]}}
                elif "framesSettled" in path:
                    if not state["register"]:
                        body = {"error": {"code": 113, "message": "method not found"}}
                    else:
                        data = {"settled": state["settled"], "waited_ms": state["waited"], "frames": 3}
                        body = {"result": {"type": "ExtensionData", "data": json.dumps(data)}}
                else:
                    body = {"error": {"code": 1}}
                raw = json.dumps(body).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *args):
                pass

        self.state = state
        self.server = socketserver.TCPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}/"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class WidgetProbe(Fixture):
    def vm(self, **kwargs):
        service = FakeVmService(**kwargs)
        self.addCleanup(service.close)
        hc.dump(os.path.join(self.run, "config.json"), dict(self.cfg(), vm_service_uri=service.base))
        return service

    def cfg(self):
        return hc.load(os.path.join(self.run, "config.json")) or {}

    def test_the_extension_payload_is_decoded(self):
        service = self.vm(waited=900)
        ok, payload = hc._vm_service_call_extension_json(service.base, "ext.hillclimb.framesSettled")
        self.assertTrue(ok)
        self.assertEqual(payload["waited_ms"], 900)
        self.assertEqual(payload["frames"], 3)

    def test_a_missing_extension_is_not_an_error_crash(self):
        service = self.vm(register=False)
        ok, payload = hc._vm_service_call_extension_json(service.base, "ext.hillclimb.framesSettled")
        self.assertFalse(ok)
        self.assertEqual(payload, {})

    def test_probe_reports_the_settle_time_and_nothing_else(self):
        self.vm(waited=420)
        code, out = run_cli("probe", self.run, "--label", "0")
        self.assertEqual(code, 0, out)
        self.assertIn("frames : settled in 0.4s", out)
        self.assertNotIn("tree", out.lower().replace("trees", ""))
        self.assertFalse(os.path.exists(os.path.join(self.run, "rounds", "0", "widget_tree.json")))

    def test_frames_that_never_settle_exit_non_zero(self):
        self.vm(settled=False, waited=20000)
        code, out, err = run_cli_both("probe", self.run, "--label", "0")
        self.assertEqual(code, 1)
        self.assertIn("still busy after 20.0s", err)

    def test_probe_without_the_extensions_says_how_to_add_them(self):
        self.vm(register=False)
        code, out, err = run_cli_both("probe", self.run, "--label", "0")
        self.assertNotEqual(code, 0)
        self.assertIn("does not register ext.hillclimb.framesSettled", err)
        self.assertIn("hc probe --install --src", err)
        self.assertIn("Nothing was captured or recorded", err)

    def test_the_probe_is_silent_when_the_app_has_no_extensions(self):
        # The capture path must be untouched for an app without the probes.
        self.vm(register=False)
        out = io.StringIO()
        with redirect_stdout(out):
            result = hc._probe_before_capture(self.run, "0")
        self.assertIsNone(result)
        self.assertEqual(out.getvalue().strip(), "")


class ProbeWiring(Fixture):
    def project(self, extra_main=""):
        root = os.path.join(self.tmp, "app")
        os.makedirs(os.path.join(root, "lib"), exist_ok=True)
        with open(os.path.join(root, "pubspec.yaml"), "w", encoding="utf-8") as fh:
            fh.write("name: demo_app\n")
        main = os.path.join(root, "lib", "main.dart")
        with open(main, "w", encoding="utf-8") as fh:
            fh.write('import "package:flutter/material.dart";\n\nvoid main() {\n'
                     + extra_main + '  runApp(const A());\n}\n')
        return root, main

    def test_it_creates_the_file_and_wires_it(self):
        root, main = self.project()
        ok, detail = hc._wire_probe_hook(self.run, os.path.join(root, "lib"))
        self.assertTrue(ok, detail)
        helper = os.path.join(root, "lib", "app", "hillclimb_debug_probe.dart")
        self.assertTrue(os.path.exists(helper))
        source = open(helper, encoding="utf-8").read()
        self.assertIn("ext.hillclimb.framesSettled", source)
        self.assertNotIn("ext.hillclimb.treeHash", source)
        self.assertIn("if (!kDebugMode || _hillclimbProbeRegistered) return;", source)
        wired = open(main, encoding="utf-8").read()
        self.assertIn("import 'package:demo_app/app/hillclimb_debug_probe.dart';", wired)
        self.assertIn("registerHillclimbDebugProbe();", wired)
        self.assertLess(wired.index("registerHillclimbDebugProbe();"), wired.index("runApp("))

    def test_it_is_idempotent(self):
        root, main = self.project()
        hc._wire_probe_hook(self.run, os.path.join(root, "lib"))
        before = open(main, encoding="utf-8").read()
        ok, detail = hc._wire_probe_hook(self.run, os.path.join(root, "lib"))
        self.assertTrue(ok, detail)
        self.assertIn("already registered", detail)
        self.assertEqual(open(main, encoding="utf-8").read(), before)

    def test_it_leaves_an_existing_navigate_hook_alone(self):
        root, main = self.project()
        hook = os.path.join(root, "lib", "app", "hillclimb_debug_extensions.dart")
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write("// existing navigate hook\n")
        ok, detail = hc._wire_probe_hook(self.run, os.path.join(root, "lib"))
        self.assertTrue(ok, detail)
        self.assertEqual(open(hook, encoding="utf-8").read(), "// existing navigate hook\n")

    def test_install_reports_that_a_reload_is_needed(self):
        root, main = self.project()
        code, out = run_cli("probe", self.run, "--install", "--src", os.path.join(root, "lib"))
        self.assertEqual(code, 0, out)
        self.assertIn("wired ext.hillclimb.framesSettled", out)
        self.assertIn("hc reload --restart", out)

    def test_an_old_probe_file_loses_the_tree_hash_on_the_next_install(self):
        root, main = self.project()
        helper = os.path.join(root, "lib", "app", "hillclimb_debug_probe.dart")
        os.makedirs(os.path.dirname(helper), exist_ok=True)
        with open(helper, "w", encoding="utf-8") as fh:
            fh.write("// old probe\nvoid registerHillclimbDebugProbe() {}\n"
                     "// ext.hillclimb.treeHash and ext.hillclimb.framesSettled\n"
                     "// developer.registerExtension('ext.hillclimb.framesSettled', ...)\n")
        ok, detail = hc._wire_probe_hook(self.run, os.path.join(root, "lib"))
        self.assertTrue(ok, detail)
        self.assertIn("dropped the tree-hash extension", detail)
        rewritten = open(helper, encoding="utf-8").read()
        self.assertNotIn("treeHash", rewritten)
        self.assertIn("ext.hillclimb.framesSettled", rewritten)


class MotionCaptureTest(unittest.TestCase):
    """--motion records beside the stills: Pillow composes the frames, ffmpeg is never involved."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.run = os.path.join(self.tmp, "run")
        os.makedirs(self.run, exist_ok=True)

    def _frames(self):
        colors = [(i * 20, 40, 200 - i * 20) for i in range(8)]
        return [png_bytes(rgb=color, w=16, h=24) for color in colors]

    def test_off_writes_nothing(self):
        self.assertIsNone(hc._capture_motion(self.run, "0", None, "off"))
        self.assertFalse(os.path.exists(hc._motion_dir(self.run, "0")))

    def test_filmstrip_writes_eight_frames_and_one_image(self):
        if not hc._has_pillow():
            self.skipTest("Pillow not installed")
        with mock.patch.object(hc, "_adb_screencap", side_effect=self._frames()):
            out = hc._capture_motion(self.run, "0", None, "filmstrip")
        motion = hc._motion_dir(self.run, "0")
        frames = sorted(f for f in os.listdir(motion) if f.startswith("frame-"))
        self.assertEqual(len(frames), 8)
        self.assertEqual(frames[0], "frame-01.png")
        self.assertTrue(out.endswith("filmstrip.png"))
        from PIL import Image
        strip = Image.open(out)
        self.assertGreater(strip.width, 16 * 8)   # wider than a single frame
        self.assertEqual(strip.height, 24)

    def test_gif_and_apng_keep_all_eight_frames(self):
        if not hc._has_pillow():
            self.skipTest("Pillow not installed")
        from PIL import Image
        for mode, name, fmt in (("gif", "motion.gif", "GIF"), ("apng", "motion.png", "PNG")):
            with mock.patch.object(hc, "_adb_screencap", side_effect=self._frames()):
                out = hc._capture_motion(self.run, mode, None, mode)
            self.assertTrue(out.endswith(name))
            image = Image.open(out)
            self.assertEqual(image.format, fmt)
            self.assertEqual(getattr(image, "n_frames", 1), 8)

    def test_unknown_mode_is_refused_without_touching_the_device(self):
        with mock.patch.object(hc, "_adb_screencap", side_effect=AssertionError("device touched")):
            buf = io.StringIO()
            with redirect_stderr(buf):
                out = hc._capture_motion(self.run, "0", None, "webm")
        self.assertIsNone(out)
        self.assertIn("unknown mode", buf.getvalue())

    def test_video_without_a_recorder_explains_itself_and_keeps_the_run(self):
        failed = subprocess.CompletedProcess(args=[], returncode=1, stdout=b"", stderr=b"/system/bin/sh: screenrecord: not found")
        with mock.patch.object(hc, "adb", return_value=failed):
            buf = io.StringIO()
            with redirect_stderr(buf):
                out = hc._capture_motion(self.run, "0", None, "video")
        self.assertIsNone(out)
        self.assertIn("screenrecord", buf.getvalue())
        self.assertIn("still captures are unaffected", buf.getvalue())
        self.assertFalse(os.path.exists(os.path.join(hc._motion_dir(self.run, "0"), "screen.mp4")))

    def test_video_pulls_the_mp4_into_the_round_folder(self):
        ok = subprocess.CompletedProcess(args=[], returncode=0, stdout=b"", stderr=b"")

        def fake_adb(args_list, device=None):
            if args_list[0] == "pull":
                with open(args_list[2], "wb") as fh:
                    fh.write(b"\x00\x00\x00\x18ftypmp42")
            return ok

        with mock.patch.object(hc, "adb", side_effect=fake_adb) as patched:
            out = hc._capture_motion(self.run, "0", None, "video")
        self.assertTrue(out.endswith(os.path.join("rounds", "0", "motion", "screen.mp4")))
        self.assertTrue(os.path.exists(out))
        calls = [call.args[0] for call in patched.call_args_list]
        self.assertEqual(calls[0][:2], ["shell", "screenrecord"])
        self.assertEqual(calls[1][0], "pull")

    def test_plan_stores_the_mode_and_prints_it(self):
        code, out = run_cli("plan", self.run, "--screen", "Settings", "--criteria", "a,b", "--motion", "gif")
        self.assertEqual(code, 0, out)
        self.assertIn("motion   : gif", out)
        with open(os.path.join(self.run, "config.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh).get("motion"), "gif")

    def test_plan_defaults_to_off(self):
        code, out = run_cli("plan", self.run, "--screen", "Settings", "--criteria", "a,b")
        self.assertEqual(code, 0, out)
        self.assertIn("motion   : off", out)
        with open(os.path.join(self.run, "config.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh).get("motion"), "off")


class StorageStateTest(unittest.TestCase):
    """A SharedPreferences snapshot: read off the device, written back, applied before a capture."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.run = os.path.join(self.tmp, "run")
        os.makedirs(self.run, exist_ok=True)

    PREFS_XML = """<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <string name="flutter.token">abc123</string>
    <boolean name="flutter.onboarded" value="true" />
    <int name="flutter.last_tab" value="2" />
    <long name="flutter.since" value="1700000000" />
    <float name="flutter.ratio" value="0.5" />
    <set name="flutter.tags">
        <string>alpha</string>
        <string>beta</string>
    </set>
</map>
"""

    def test_the_xml_keeps_each_value_type(self):
        prefs = hc._parse_prefs_xml(self.PREFS_XML)
        self.assertEqual(prefs["flutter.token"], "abc123")
        self.assertIs(prefs["flutter.onboarded"], True)
        self.assertEqual(prefs["flutter.last_tab"], 2)
        self.assertEqual(prefs["flutter.since"], 1700000000)
        self.assertAlmostEqual(prefs["flutter.ratio"], 0.5)
        self.assertEqual(prefs["flutter.tags"], ["alpha", "beta"])

    def test_the_round_trip_keeps_every_key(self):
        prefs = hc._parse_prefs_xml(self.PREFS_XML)
        again = hc._parse_prefs_xml(hc._prefs_xml(prefs))
        self.assertEqual(again, prefs)

    def test_special_characters_survive_the_round_trip(self):
        prefs = {"flutter.note": 'a & b < c > d "e"'}
        again = hc._parse_prefs_xml(hc._prefs_xml(prefs))
        self.assertEqual(again["flutter.note"], prefs["flutter.note"])

    def test_save_reads_the_app_prefs_into_one_file(self):
        calls = []

        def fake_adb(args_list, device=None):
            calls.append(args_list)
            if args_list[:3] == ["shell", "run-as", "com.demo"] and args_list[3] == "ls":
                return subprocess.CompletedProcess(args_list, 0, b"FlutterSharedPreferences.xml\n", b"")
            if args_list[3:5] == ["cat", "shared_prefs/FlutterSharedPreferences.xml"]:
                return subprocess.CompletedProcess(args_list, 0, self.PREFS_XML.encode(), b"")
            return subprocess.CompletedProcess(args_list, 0, b"", b"")

        with mock.patch.object(hc, "adb", side_effect=fake_adb):
            ok, detail, path = hc._save_storage_state(self.run, "emulator-5554", "com.demo")
        self.assertTrue(ok, detail)
        state = json.load(open(path, encoding="utf-8"))
        self.assertEqual(state["package"], "com.demo")
        self.assertEqual(state["prefs"]["flutter.last_tab"], 2)
        self.assertEqual(len(state["prefs"]), 6)

    def test_save_explains_a_release_build_instead_of_writing_nothing(self):
        def fake_adb(args_list, device=None):
            return subprocess.CompletedProcess(args_list, 1, b"", b"run-as: package not debuggable")

        with mock.patch.object(hc, "adb", side_effect=fake_adb):
            ok, detail, path = hc._save_storage_state(self.run, None, "com.demo")
        self.assertFalse(ok)
        self.assertIn("debuggable", detail)
        self.assertFalse(os.path.exists(hc._storage_state_path(self.run)))

    def test_apply_writes_the_snapshot_back_onto_the_device(self):
        path = os.path.join(self.run, "state.json")
        hc.dump(path, {"package": "com.demo", "prefs": {"flutter.token": "abc", "flutter.onboarded": True}})
        seen = {}

        def fake_stdin(parts, data, device=None):
            seen["parts"] = parts
            seen["data"] = data
            return subprocess.CompletedProcess(parts, 0, b"", b"")

        with mock.patch.object(hc, "_adb_shell_stdin", side_effect=fake_stdin), \
                mock.patch.object(hc, "adb", return_value=subprocess.CompletedProcess([], 0, b"", b"")):
            ok, detail = hc._apply_storage_state(self.run, "emulator-5554", path)
        self.assertTrue(ok, detail)
        self.assertEqual(seen["parts"][:3], ["run-as", "com.demo", "sh"])
        self.assertIn("FlutterSharedPreferences.xml", seen["parts"][-1])
        self.assertIn("flutter.token", seen["data"])
        self.assertIn("<boolean name=\"flutter.onboarded\" value=\"true\" />", seen["data"])

    def test_apply_says_so_when_the_write_is_refused(self):
        path = os.path.join(self.run, "state.json")
        hc.dump(path, {"package": "com.demo", "prefs": {"flutter.token": "abc"}})
        refused = subprocess.CompletedProcess([], 1, b"", b"run-as: package not debuggable")
        with mock.patch.object(hc, "_adb_shell_stdin", return_value=refused), \
                mock.patch.object(hc, "adb", return_value=subprocess.CompletedProcess([], 0, b"", b"")):
            ok, detail = hc._apply_storage_state(self.run, None, path)
        self.assertFalse(ok)
        self.assertIn("debuggable", detail)

    def test_apply_without_a_snapshot_says_what_to_run(self):
        ok, detail = hc._apply_storage_state(self.run, None, None)
        self.assertFalse(ok)
        self.assertIn("no usable storage state", detail)

    def test_plan_prints_and_stores_the_snapshot_path(self):
        code, out = run_cli("plan", self.run, "--screen", "Home", "--criteria", "a,b",
                            "--storage-state", "/tmp/session.json")
        self.assertEqual(code, 0, out)
        self.assertIn("storage  : /tmp/session.json", out)
        self.assertEqual(json.load(open(os.path.join(self.run, "config.json"), encoding="utf-8"))["storage_state"],
                         "/tmp/session.json")

    def test_plan_defaults_to_no_snapshot(self):
        code, out = run_cli("plan", self.run, "--screen", "Home", "--criteria", "a,b")
        self.assertEqual(code, 0, out)
        self.assertIn("storage  : none", out)
