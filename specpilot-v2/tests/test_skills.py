#!/usr/bin/env python3
"""Structural and installation tests for SpecPilot v2.

    python3 -m unittest discover -s specpilot-v2/tests -v
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
V1 = V2.parent / "specpilot"
SKILLS = V2 / ".agents" / "skills"
CORE = V2 / "specpilot-core"
PY = sys.executable
EXPECTED = [
    "speckit-constitution", "speckit-specify", "speckit-clarify", "speckit-plan",
    "speckit-tasks", "speckit-analyze", "speckit-checklist", "speckit-implement",
    "speckit-converge",
]


def run(args: list[str], cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(cwd or V2), capture_output=True, text=True, env=env)


class Shape(unittest.TestCase):
    def test_exactly_the_nine_skills(self):
        found = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
        self.assertEqual(found, sorted(EXPECTED))

    def test_frontmatter_matches_the_folder(self):
        for name in EXPECTED:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), name)
            front = text[4:text.index("\n---\n", 4)]
            self.assertRegex(front, rf"(?m)^name: {name}$")
            desc = re.search(r"(?m)^description: \"(.+)\"$", front)
            self.assertIsNotNone(desc, f"{name} needs a quoted single-line description")
            self.assertGreater(len(desc.group(1)), 120, name)
            self.assertIn(f"/{name}", desc.group(1), name)
            self.assertIn("Part of SpecPilot", desc.group(1), name)

    def test_each_skill_names_the_shared_bundle(self):
        for name in EXPECTED:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("../specpilot-core/", text, name)
            self.assertIn("## Before it runs", text, name)
            self.assertIn("## The command", text, name)

    def test_bundle_paths_in_each_skill_resolve(self):
        for name in EXPECTED:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            for path in set(re.findall(r"\.\./specpilot-core/([\w./-]+)", text)):
                self.assertTrue((CORE / path.rstrip("/")).exists(), f"{name} names {path}")

    def test_no_unresolved_placeholders(self):
        for name in EXPECTED:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            for token in ("{SCRIPT}", "{ARGS}", "__SPECKIT_COMMAND_"):
                self.assertNotIn(token, text, f"{name} still carries {token}")

    def test_lessons_protocol(self):
        for name in EXPECTED:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(text.count("](lessons.md)"), 1, name)
            self.assertTrue((SKILLS / name / "lessons.md").is_file(), name)

    def test_core_bundle_is_complete(self):
        for rel in ("scripts/sp_init.py",
                    "scripts/python/check_prerequisites.py",
                    "scripts/python/resolve_template.py",
                    "scripts/python/setup_plan.py",
                    "scripts/python/setup_tasks.py",
                    "scripts/bash/setup-plan.sh",
                    "scripts/powershell/setup-plan.ps1",
                    "templates/spec-template.md",
                    "templates/plan-template.md",
                    "templates/tasks-template.md",
                    "templates/checklist-template.md",
                    "templates/constitution-template.md",
                    "extensions/git/scripts/python/create_new_feature_branch.py",
                    "README.md"):
            self.assertTrue((CORE / rel).is_file(), rel)
        self.assertFalse((CORE / "SKILL.md").exists(), "the bundle must not look like a skill")

    def test_generator_is_up_to_date(self):
        result = run([PY, "tools/build_skills.py", "--check"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_v1_is_untouched(self):
        v1_skill = (V1 / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(v1_skill, r"(?m)^name: specpilot$")
        self.assertEqual(len(list((V1 / "commands").glob("*.md"))), 22)


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="specpilot-v2-"))
        self.home = self.tmp / "home"
        (self.home / ".claude").mkdir(parents=True)
        self.project = self.tmp / "project"
        self.project.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def install(self, *args: str) -> subprocess.CompletedProcess:
        env = dict(os.environ, HOME=str(self.home))
        return run(["sh", str(V2 / "sp2-install.sh"), "--claude", *args], env=env)

    def test_install_puts_skills_and_bundle_side_by_side(self):
        result = self.install("--project", str(self.project))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        target = self.home / ".claude/skills"
        for name in EXPECTED:
            self.assertTrue((target / name / "SKILL.md").is_file(), name)
        self.assertTrue((target / "specpilot-core/scripts/sp_init.py").is_file())

    def test_installed_bundle_bootstraps_a_project(self):
        self.install("--project", str(self.project))
        installed_core = self.home / ".claude/skills/specpilot-core"
        check = run([PY, str(installed_core / "scripts/sp_init.py"), "--project", str(self.project), "--check"])
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertTrue((self.project / ".specify/templates/spec-template.md").is_file())

    def test_installed_skill_runs_its_script_from_the_new_location(self):
        self.install("--project", str(self.project))
        installed = self.home / ".claude/skills/speckit-specify/SKILL.md"
        text = installed.read_text(encoding="utf-8")
        script = re.search(r"python3 (\.\./specpilot-core/scripts/python/[\w.-]+\.py[^`\n]*)", text)
        self.assertIsNotNone(script)
        argv = script.group(1).split()
        argv[0] = str((installed.parent / argv[0]).resolve())
        result = run([PY, *argv], cwd=self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("User Scenarios & Testing", json.loads(result.stdout)["TEMPLATE_CONTENT"])

    def test_check_mode_reports_without_writing(self):
        result = self.install("--project", str(self.project), "--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("MISSING", result.stdout)
        self.assertFalse((self.home / ".claude/skills/speckit-specify").exists())

    def test_reinstall_replaces_a_stale_copy(self):
        self.install("--project", str(self.project), "--no-bootstrap")
        stale = self.home / ".claude/skills/speckit-plan/SKILL.md"
        stale.write_text("stale\n", encoding="utf-8")
        self.install("--project", str(self.project), "--no-bootstrap")
        self.assertIn("name: speckit-plan", stale.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
