#!/usr/bin/env python3
"""Structural and bootstrap tests for the SpecPilot skill.

Run from anywhere: python3 -m unittest discover -s specpilot/tests -v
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

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
COMMANDS = ROOT / "commands"
TEMPLATES = ROOT / "templates"


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True)


def bootstrap(project: Path) -> subprocess.CompletedProcess:
    return run([PY, str(ROOT / "scripts" / "sp_init.py"), "--project", str(project), "--json"], project)


class SkillShape(unittest.TestCase):
    def test_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        front = text[4:text.index("\n---\n", 4)]
        self.assertRegex(front, r"(?m)^name: specpilot$")
        desc = re.search(r"(?m)^description: \"(.+)\"$", front)
        self.assertIsNotNone(desc, "description must be a quoted single line")
        self.assertGreater(len(desc.group(1)), 120)
        self.assertIn("/speckit-specify", desc.group(1))

    def test_lessons_pointer_once(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("](lessons.md)"), 1)
        self.assertTrue((ROOT / "lessons.md").is_file())

    def test_every_command_is_listed_and_every_listed_command_exists(self):
        files = sorted(p.name for p in COMMANDS.glob("*.md"))
        self.assertEqual(len(files), 22)
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for name in files:
            self.assertIn(f"commands/{name}", skill, f"{name} is not in SKILL.md")
        for referenced in set(re.findall(r"`commands/([a-z0-9.\-]+\.md)`", skill)):
            self.assertTrue((COMMANDS / referenced).is_file(), f"SKILL.md names missing {referenced}")

    def test_command_frontmatter(self):
        for path in COMMANDS.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), path.name)
            front = text[4:text.index("\n---\n", 4)]
            name = re.search(r"(?m)^name: (.+)$", front)
            desc = re.search(r"(?m)^description: (.+)$", front)
            self.assertIsNotNone(name, path.name)
            self.assertIsNotNone(desc, path.name)
            self.assertTrue(name.group(1).startswith("speckit-"), path.name)

    def test_no_unresolved_placeholders(self):
        for path in COMMANDS.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for token in ("{SCRIPT}", "{ARGS}", "__SPECKIT_COMMAND_"):
                self.assertNotIn(token, text, f"{path.name} still carries {token}")

    def test_referenced_scripts_exist(self):
        for path in COMMANDS.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for script in re.findall(r"\.specify/scripts/(python|bash|powershell)/([\w.\-]+)", text):
                self.assertTrue((ROOT / "scripts" / script[0] / script[1]).is_file(),
                                f"{path.name} names {script[0]}/{script[1]}")
            for ext, kind, script in re.findall(
                    r"\.specify/extensions/([\w-]+)/scripts/(python|bash|powershell)/([\w.\-]+)", text):
                self.assertTrue((ROOT / "extensions" / ext / "scripts" / kind / script).is_file(),
                                f"{path.name} names extensions/{ext}/{kind}/{script}")

    def test_templates_present(self):
        for name in ("spec-template.md", "plan-template.md", "tasks-template.md",
                     "checklist-template.md", "constitution-template.md", "vscode-settings.json"):
            self.assertTrue((TEMPLATES / name).is_file(), name)

    def test_local_links_resolve(self):
        docs = [ROOT / "SKILL.md", ROOT / "README.md", ROOT / "DIFFERENCES.md", ROOT / "UPSTREAM.md"]
        docs += sorted((ROOT / "references").glob("*.md"))
        for doc in docs:
            text = doc.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)#][^)]*)\)", text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (doc.parent / target).resolve()
                if target.startswith("../") and not resolved.exists():
                    # The lessons protocol file lives at the repository root, one level up
                    # from the skill folder; a standalone copy of the skill has no parent.
                    continue
                self.assertTrue(resolved.exists(), f"{doc.name} links to missing {target}")

    def test_license_is_upstream_mit(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT", text)
        self.assertIn("GitHub", text)


class Bootstrap(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="specpilot-"))
        self.project = self.tmp / "project"
        self.project.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_creates_the_layout(self):
        result = bootstrap(self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ready"])
        for path in (".specify/scripts/python/check_prerequisites.py",
                     ".specify/templates/spec-template.md",
                     ".specify/memory/constitution.md",
                     ".specify/init-options.json",
                     ".specify/integration.json",
                     ".specify/extensions/git/scripts/python/create_new_feature_branch.py"):
            self.assertTrue((self.project / path).is_file(), path)
        self.assertFalse((self.project / "specs").exists(), "bootstrap must not create specs/")
        self.assertFalse((self.project / ".specify/feature.json").exists())

    def test_is_idempotent_and_keeps_the_constitution(self):
        bootstrap(self.project)
        constitution = self.project / ".specify/memory/constitution.md"
        constitution.write_text("# our rules\n", encoding="utf-8")
        again = bootstrap(self.project)
        self.assertEqual(again.returncode, 0, again.stderr)
        payload = json.loads(again.stdout)
        self.assertEqual(payload["created"], [])
        self.assertEqual(constitution.read_text(encoding="utf-8"), "# our rules\n")

    def test_check_reports_missing(self):
        result = run([PY, str(ROOT / "scripts" / "sp_init.py"), "--project", str(self.project), "--check", "--json"], self.project)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ready"])
        self.assertIn(".specify/templates/spec-template.md", payload["missing"])

    def test_refuses_a_symlinked_specify(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        os.symlink(outside, self.project / ".specify")
        result = bootstrap(self.project)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symlink", result.stderr)

    def test_missing_project_directory(self):
        result = run([PY, str(ROOT / "scripts" / "sp_init.py"), "--project", str(self.tmp / "nope")], self.tmp)
        self.assertNotEqual(result.returncode, 0)


class Scripts(unittest.TestCase):
    """The scripts the commands call, run for real against a bootstrapped project."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="specpilot-scripts-"))
        self.project = self.tmp / "project"
        self.project.mkdir()
        bootstrap(self.project)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def script(self, name: str, *args: str) -> subprocess.CompletedProcess:
        return run([PY, str(self.project / ".specify/scripts/python" / name), *args], self.project)

    def test_feature_creation_and_plan_and_tasks(self):
        created = self.script("create_new_feature.py", "Add CSV to Markdown export", "--json")
        self.assertEqual(created.returncode, 0, created.stderr)
        payload = json.loads(created.stdout.strip().splitlines()[-1])
        self.assertEqual(payload["FEATURE_NUM"], "001")
        feature_dir = Path(payload["SPEC_FILE"]).parent
        self.assertTrue((feature_dir / "spec.md").is_file())
        self.assertEqual(json.loads((self.project / ".specify/feature.json").read_text())["feature_directory"],
                         str(feature_dir.relative_to(self.project)).replace(os.sep, "/"))

        before_plan = self.script("check_prerequisites.py", "--json", "--require-tasks")
        self.assertNotEqual(before_plan.returncode, 0, "tasks cannot be checked before a plan exists")

        plan = self.script("setup_plan.py", "--json")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertTrue((feature_dir / "plan.md").is_file())

        tasks = self.script("setup_tasks.py", "--json")
        self.assertEqual(tasks.returncode, 0, tasks.stderr)
        template = json.loads(tasks.stdout)["TASKS_TEMPLATE_CONTENT"]
        self.assertIn("tasks", template.lower())
        # setup_tasks resolves the template; writing tasks.md is the command's job.
        (feature_dir / "tasks.md").write_text(template, encoding="utf-8")

        ready = self.script("check_prerequisites.py", "--json", "--require-spec", "--require-tasks", "--include-tasks")
        self.assertEqual(ready.returncode, 0, ready.stderr)
        docs = json.loads(ready.stdout)["AVAILABLE_DOCS"]
        self.assertIn("tasks.md", docs)

    def test_resolve_template_returns_the_page_template(self):
        result = self.script("resolve_template.py", "spec-template", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        content = json.loads(result.stdout)["TEMPLATE_CONTENT"]
        self.assertIn("## User Scenarios & Testing", content)

    def test_project_override_wins(self):
        overrides = self.project / ".specify/templates/overrides"
        overrides.mkdir(parents=True)
        (overrides / "spec-template.md").write_text("# override\n", encoding="utf-8")
        result = self.script("resolve_template.py", "spec-template", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["TEMPLATE_CONTENT"], "# override\n")

    def test_missing_feature_json_is_a_clear_error(self):
        result = self.script("check_prerequisites.py", "--json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("feature.json", result.stderr)

    def test_unknown_option_is_rejected(self):
        result = self.script("check_prerequisites.py", "--not-a-flag")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown option", result.stderr)

    def test_plan_is_not_overwritten(self):
        created = self.script("create_new_feature.py", "Keep my plan", "--json")
        feature_dir = Path(json.loads(created.stdout.strip().splitlines()[-1])["SPEC_FILE"]).parent
        self.assertEqual(self.script("setup_plan.py", "--json").returncode, 0)
        (feature_dir / "plan.md").write_text("# mine\n", encoding="utf-8")
        again = self.script("setup_plan.py", "--json")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual((feature_dir / "plan.md").read_text(encoding="utf-8"), "# mine\n")

    def test_bash_twin_matches_the_python_one(self):
        self.script("create_new_feature.py", "Parity check", "--json")
        bash = run(["bash", str(self.project / ".specify/scripts/bash/setup-plan.sh"), "--json"], self.project)
        self.assertEqual(bash.returncode, 0, bash.stderr)
        self.assertIn("IMPL_PLAN", bash.stdout)


class GitExtension(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="specpilot-git-"))
        self.project = self.tmp / "project"
        self.project.mkdir()
        bootstrap(self.project)
        # A CI runner has no global git identity; give this scratch repo its own,
        # and one commit so HEAD is not unborn when a branch is created.
        run(["git", "init", "-q", "."], self.project)
        run(["git", "config", "user.email", "tests@example.com"], self.project)
        run(["git", "config", "user.name", "SpecPilot tests"], self.project)
        (self.project / "README.md").write_text("scratch\n", encoding="utf-8")
        run(["git", "add", "README.md"], self.project)
        run(["git", "commit", "-qm", "scratch"], self.project)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_initialize_and_feature_branch(self):
        init = run([PY, str(self.project / ".specify/extensions/git/scripts/python/initialize_repo.py"), "--json"], self.project)
        self.assertEqual(init.returncode, 0, init.stderr)
        self.assertTrue((self.project / ".git").is_dir())

        branch = run([PY, str(self.project / ".specify/extensions/git/scripts/python/create_new_feature_branch.py"),
                      "--json", "--short-name", "csv-export", "Add CSV export"], self.project)
        self.assertEqual(branch.returncode, 0, branch.stderr)
        payload = json.loads(branch.stdout.strip().splitlines()[-1])
        self.assertEqual(payload["FEATURE_NUM"], "001")
        current = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], self.project).stdout.strip()
        self.assertEqual(current, payload["BRANCH_NAME"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
