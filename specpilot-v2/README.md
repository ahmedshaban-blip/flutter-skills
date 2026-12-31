# SpecPilot v2: one skill per command

SpecPilot v1 is one skill that routes a request to a command file. This folder is the same
pipeline split the other way: nine skills, one per stage, so each stage appears in the
agent's `/` list by its own name and can be invoked on its own.

The command logic is unchanged. Every `SKILL.md` here is a wrapper around a command body
that already exists in [`../specpilot/commands/`](../specpilot/commands/), which in turn is
spec-kit's own text at a pinned commit. `tools/build_skills.py` does the wrapping, so a
stage can be regenerated rather than retyped.

## The nine skills

| Skill | Stage | Writes |
| --- | --- | --- |
| `speckit-constitution` | the project's binding principles, once per project | `.specify/memory/constitution.md` |
| `speckit-specify` | the feature specification | `specs/NNN-slug/spec.md`, `checklists/requirements.md`, `.specify/feature.json` |
| `speckit-clarify` | up to five questions, answers encoded into the spec | `spec.md` |
| `speckit-plan` | the plan and its design artifacts | `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` |
| `speckit-tasks` | the dependency-ordered task list | `tasks.md` |
| `speckit-analyze` | a read-only consistency pass over spec, plan and tasks | nothing |
| `speckit-checklist` | a requirements-quality checklist | `checklists/<name>.md` |
| `speckit-implement` | executes the tasks | code, tests, `tasks.md` ticked |
| `speckit-converge` | compares the code against the spec and appends what is left | `tasks.md`, or nothing |

Order: constitution once, then specify → clarify → plan → tasks → analyze → implement →
converge, with `checklist` wherever a requirements review is wanted.

Not here, on purpose: `bug.assess`, `bug.fix`, `bug.test`, `assess.intake` … `assess.decide`,
and the five `git.*` commands. They are separate processes, not stages of this pipeline, and
they stay in the [`specpilot`](../specpilot/) skill.

## Layout

```text
specpilot-v2/
├── .agents/skills/
│   ├── speckit-constitution/SKILL.md   each skill, with its own lessons.md
│   ├── speckit-specify/SKILL.md
│   ├── ... nine folders
├── specpilot-core/                     the shared bundle: one copy, not nine
│   ├── scripts/{python,bash,powershell}/
│   ├── scripts/sp_init.py              bootstraps .specify/ in a project
│   ├── templates/
│   └── extensions/{git,bug,assess}/
├── tools/build_skills.py               regenerates the nine SKILL.md files
├── sp2-install.sh, sp2.cmd
└── tests/
```

Every skill points at `../specpilot-core/` for its scripts and templates, which is where the
bundle sits after installation: the nine skill folders and `specpilot-core` land side by
side in the agent's skills directory.

## Install

```bash
./sp2-install.sh                      # every agent found, plus bootstrap ./.specify
./sp2-install.sh --claude --project ../app
./sp2-install.sh --all --no-bootstrap
./sp2-install.sh --check              # report, write nothing
```

What it does: copies the nine `speckit-*` folders and `specpilot-core` into each chosen
skills directory, then runs `specpilot-core/scripts/sp_init.py` against the project so
`.specify/` exists with the scripts, templates and extension files the stages call. It then
verifies every installed `SKILL.md` and the bundle it points at, and exits non-zero if
either is missing.

Manual install is the same copy, without the script:

```bash
cp -R specpilot-v2/.agents/skills/speckit-* <skills-dir>/
cp -R specpilot-v2/specpilot-core <skills-dir>/
python3 <skills-dir>/specpilot-core/scripts/sp_init.py --project .
```

## Regenerating

`python3 tools/build_skills.py` rewrites the nine `SKILL.md` files from
`../specpilot/commands/`. `--check` fails when an installed file has drifted from its source,
which is what CI runs.

## Requires

Python 3.9+, standard library only. Git for the `git.*` commands in the shared bundle.

## Limits

The behavioural differences from spec-kit are the ones already recorded in
[`../specpilot/DIFFERENCES.md`](../specpilot/DIFFERENCES.md): no `specify` CLI, `/memory/`
corrected to `.specify/memory/`, hooks read and obeyed rather than executed by a runtime,
Python 3.9. This folder adds packaging only, listed in [DIFFERENCES.md](DIFFERENCES.md).

## Provenance

MIT, copyright GitHub, Inc. The commit, the files copied and the refresh command are in
[UPSTREAM.md](UPSTREAM.md).
