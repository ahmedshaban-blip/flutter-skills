#!/usr/bin/env python3
"""Create or refresh the .specify/ structure a SpecPilot project needs.

This is the packaging layer that replaces `specify init`: it copies the bundled
scripts, page templates and extension scripts into the project at the same
paths spec-kit uses, then seeds the files `specify init` would seed. It never
touches specs/, .specify/feature.json, or an existing constitution.

    python3 scripts/sp_init.py                 # bootstrap ./
    python3 scripts/sp_init.py --project DIR   # bootstrap DIR
    python3 scripts/sp_init.py --check         # report only, exit 1 if incomplete
    python3 scripts/sp_init.py --json          # machine-readable result
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
INIT_OPTIONS = {
    "script": "py",
    "feature_numbering": "sequential",
    "ai": "specpilot",
    "ai_skills": True,
}
INTEGRATION = {
    "default_integration": "specpilot",
    "integration_settings": {"specpilot": {"invoke_separator": "-"}},
}
REQUIRED = [
    ".specify/scripts/python/check_prerequisites.py",
    ".specify/scripts/python/resolve_template.py",
    ".specify/scripts/python/setup_plan.py",
    ".specify/scripts/python/setup_tasks.py",
    ".specify/scripts/python/create_new_feature.py",
    ".specify/templates/spec-template.md",
    ".specify/templates/plan-template.md",
    ".specify/templates/tasks-template.md",
    ".specify/templates/checklist-template.md",
    ".specify/templates/constitution-template.md",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_layout(project: Path) -> None:
    """Refuse a .specify that is a symlink or resolves outside the project."""
    specify = project / ".specify"
    if specify.is_symlink():
        fail(f"{specify} is a symlink; refusing to write through it")
    if specify.exists() and not specify.is_dir():
        fail(f"{specify} exists and is not a directory")
    real_project = project.resolve()
    real_specify = (specify.resolve() if specify.exists() else real_project / ".specify")
    if real_specify != real_project / ".specify":
        fail(f"{specify} resolves outside the project root; refusing to write")


def copy_bundle(src: Path, dst: Path, result: dict, label: str, pattern: str = "*") -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for item in sorted(src.glob(pattern)):
        if not item.is_file():
            continue
        target = dst / item.name
        existed = target.exists()
        same = existed and target.read_bytes() == item.read_bytes()
        if not same:
            shutil.copy2(item, target)
            result["updated" if existed else "created"].append(str(target))
        else:
            result["unchanged"].append(str(target))
        if item.suffix in {".sh", ".py"}:
            target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    result["bundles"].append(label)


def copy_tree(src: Path, dst: Path, result: dict, label: str, suffixes: tuple[str, ...]) -> None:
    for item in sorted(src.rglob("*")):
        if item.is_file() and item.suffix in suffixes:
            target = dst / item.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            same = target.exists() and target.read_bytes() == item.read_bytes()
            if not same:
                result["updated" if target.exists() else "created"].append(str(target))
                shutil.copy2(item, target)
                if item.suffix in {".sh", ".py"}:
                    target.chmod(target.stat().st_mode | stat.S_IXUSR)
            else:
                result["unchanged"].append(str(target))
    result["bundles"].append(label)


def write_json_once(path: Path, payload: dict, result: dict) -> None:
    if path.exists():
        result["unchanged"].append(str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    result["created"].append(str(path))


def bootstrap(project: Path) -> dict:
    check_layout(project)
    result: dict = {"project": str(project), "created": [], "updated": [],
                    "unchanged": [], "bundles": [], "ready": False}
    specify = project / ".specify"

    copy_bundle(SKILL_ROOT / "scripts" / "python", specify / "scripts" / "python", result, "scripts/python", "*.py")
    copy_bundle(SKILL_ROOT / "scripts" / "bash", specify / "scripts" / "bash", result, "scripts/bash", "*.sh")
    copy_bundle(SKILL_ROOT / "scripts" / "powershell", specify / "scripts" / "powershell", result, "scripts/powershell", "*.ps1")
    copy_bundle(SKILL_ROOT / "templates", specify / "templates", result, "templates", "*.md")
    copy_bundle(SKILL_ROOT / "templates", specify / "templates", result, "templates", "*.json")
    for ext in ("git", "bug", "assess"):
        base = SKILL_ROOT / "extensions" / ext
        if base.is_dir():
            copy_tree(base, specify / "extensions" / ext, result, f"extensions/{ext}", (".py", ".sh", ".ps1", ".yml"))

    constitution = specify / "memory" / "constitution.md"
    if constitution.exists():
        result["unchanged"].append(str(constitution))
    else:
        template = SKILL_ROOT / "templates" / "constitution-template.md"
        constitution.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(template, constitution)
        result["created"].append(str(constitution))

    write_json_once(specify / "init-options.json", INIT_OPTIONS, result)
    write_json_once(specify / "integration.json", INTEGRATION, result)

    result["missing"] = [p for p in REQUIRED if not (project / p).is_file()]
    result["ready"] = not result["missing"]
    return result


def check(project: Path) -> dict:
    missing = [p for p in REQUIRED if not (project / p).is_file()]
    return {"project": str(project), "missing": missing, "ready": not missing}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bootstrap .specify/ for SpecPilot.")
    parser.add_argument("--project", default=".", help="project directory (default: current directory)")
    parser.add_argument("--check", action="store_true", help="report only; do not write")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    project = Path(args.project).expanduser()
    if not project.is_dir():
        fail(f"project directory does not exist: {project}")
    project = project.resolve()

    if sys.version_info < (3, 9):
        print("WARNING: SpecPilot's scripts need Python 3.9 or newer", file=sys.stderr)

    result = check(project) if args.check else bootstrap(project)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"project: {project}")
        for key in ("created", "updated", "unchanged"):
            for path in result.get(key, []):
                print(f"{key:9} {os.path.relpath(path, project)}")
        if result["missing"]:
            print("MISSING:")
            for path in result["missing"]:
                print(f"  {path}")
        print("ready" if result["ready"] else "not ready")
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
