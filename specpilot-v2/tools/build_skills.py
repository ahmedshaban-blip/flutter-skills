#!/usr/bin/env python3
"""Build the nine per-command skills of specpilot-v2 from the ported command files.

The command bodies are not retyped here. Each one is read from
`../specpilot/commands/<name>.md`, which holds spec-kit's own text with the
placeholders already resolved, and wrapped in a SKILL.md with the shared
preamble that every skill in this folder carries.

    python3 tools/build_skills.py            # rewrite .agents/skills/*
    python3 tools/build_skills.py --check    # fail if anything is out of date
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
SOURCE = V2.parent / "specpilot" / "commands"
OUT = V2 / ".agents" / "skills"

LESSONS_POINTER = (
    "Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. "
    "Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../../../LESSONS.md)."
)

# name -> (one-line purpose, what it writes, what usually runs next)
COMMANDS = {
    "constitution": (
        "Create or update the project constitution from interactive or provided principle inputs.",
        "`.specify/memory/constitution.md`",
        "`/speckit-specify` for the first feature, or `/speckit-plan` if a spec already exists.",
    ),
    "specify": (
        "Create or update the feature specification from a natural language feature description.",
        "`specs/NNN-slug/spec.md`, `specs/NNN-slug/checklists/requirements.md`, `.specify/feature.json`",
        "`/speckit-clarify` when the spec still has open questions, otherwise `/speckit-plan`.",
    ),
    "clarify": (
        "Identify underspecified areas in the current feature spec by asking up to 5 highly targeted "
        "clarification questions and encoding answers back into the spec.",
        "`specs/NNN-slug/spec.md`, with each answer encoded into the section it belongs to",
        "`/speckit-plan`.",
    ),
    "plan": (
        "Execute the implementation planning workflow using the plan template to generate design artifacts.",
        "`plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`",
        "`/speckit-tasks`.",
    ),
    "tasks": (
        "Generate an actionable, dependency-ordered tasks.md for the feature based on available design artifacts.",
        "`specs/NNN-slug/tasks.md`",
        "`/speckit-analyze` for a consistency pass, then `/speckit-implement`.",
    ),
    "analyze": (
        "Perform a non-destructive cross-artifact consistency and quality analysis across spec.md, plan.md "
        "and tasks.md after task generation.",
        "nothing. It reports findings with a severity and a location.",
        "`/speckit-implement` once no finding is `CRITICAL`.",
    ),
    "checklist": (
        "Generate a custom requirements-quality checklist for the current feature from the user's request.",
        "`specs/NNN-slug/checklists/<name>.md`",
        "`/speckit-implement`, or `/speckit-analyze` when the checklist exposes a gap.",
    ),
    "implement": (
        "Execute the implementation plan by processing and executing all tasks defined in tasks.md.",
        "the application code and tests, and `tasks.md` with completed items marked `[X]`",
        "`/speckit-converge`, which checks the code against the spec instead of trusting checkboxes.",
    ),
    "converge": (
        "Assess the current codebase against the feature's spec, plan and tasks, then append any remaining "
        "unbuilt work as new tasks to tasks.md so implement can complete it.",
        "`tasks.md`, with a new `## Phase N: Convergence` section, or nothing when the code converges",
        "`/speckit-implement` if tasks were appended, otherwise review and open a pull request.",
    ),
}


def split_front(text: str) -> tuple[str, str]:
    end = text.index("\n---\n", 4)
    return text[4:end], text[end + 5 :]


def script_line(front: str) -> str:
    match = re.search(r"(?m)^\s*py:\s*(.+)$", front)
    if not match:
        return ""
    path, _, args = match.group(1).strip().partition(" ")
    return f"python3 ../specpilot-core/{Path(path).as_posix()}" + (f" {args}" if args else "")


def render(name: str, source: Path) -> str:
    front, body = split_front(source.read_text(encoding="utf-8"))
    purpose, writes, nxt = COMMANDS[name]
    script = script_line(front)
    body = body.lstrip("\n")

    parts = [
        "---",
        f"name: speckit-{name}",
        f'description: "{purpose} Use when the user asks for spec-driven development at this stage, '
        f"types `/speckit-{name}`, or the request is exactly this step of the pipeline. "
        f"Part of SpecPilot: it runs one stage of the spec-kit workflow and leaves the artifacts the next "
        f'stage reads."',
        "---",
        "",
        f"# /speckit-{name}",
        LESSONS_POINTER,
        "",
        f"This is the `/speckit-{name}` stage of SpecPilot, a port of "
        "[github/spec-kit](https://github.com/github/spec-kit). It writes "
        f"{writes}. When it is done, the next stage is {nxt}",
        "",
        "## Before it runs",
        "",
        "1. **The shared bundle.** Scripts, page templates and extension files live once, in "
        "`../specpilot-core/`, next to this skill in the skills directory. Nothing here duplicates them. "
        "If that folder is missing, this skill was installed without it: re-run `sp2-install.sh`.",
        "2. **The project needs `.specify/`.** Check for `.specify/templates/spec-template.md`. If it is "
        "missing, create it with the bundle's bootstrap and report the paths it wrote:",
        "",
        "   ```bash",
        "   python3 ../specpilot-core/scripts/sp_init.py --project <project-root>",
        "   ```",
        "",
        "3. **Run its script** from the project root, `python3` on macOS and Linux, `python` on Windows. "
        + (f"The one this stage calls is `{script}`." if script else
           "This stage calls no script; it works on the artifacts directly."),
        "4. **`$ARGUMENTS`** below means the text the user gave with the request, verbatim. An empty "
        "argument is not a reason to ask again when the conversation already carries it.",
        "5. **Hooks** apply only when `.specify/extensions.yml` exists. Read the hook sections in the "
        "command below; skip them silently when the file does not.",
        "",
        "## The command",
        "",
        body,
    ]
    return "\n".join(parts).rstrip("\n") + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args(argv)

    drift = []
    for name in COMMANDS:
        source = SOURCE / f"{name}.md"
        if not source.is_file():
            print(f"ERROR: missing source command {source}", file=sys.stderr)
            return 1
        target = OUT / f"speckit-{name}" / "SKILL.md"
        content = render(name, source)
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                drift.append(str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        lessons = target.parent / "lessons.md"
        if not lessons.is_file():
            lessons.write_text(
                "# Lessons\n\nAppend-only. Nothing logged yet; the format and the rules are in "
                "[../../../LESSONS.md](../../../LESSONS.md).\n",
                encoding="utf-8",
            )
        print(f"wrote {target.relative_to(V2)}")

    if args.check and drift:
        for path in drift:
            print(f"out of date: {path}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
