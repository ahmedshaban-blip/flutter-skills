# End-to-end evidence

Run on 2026-12-31 against the installed copy, not against the repository: nine skills and
the shared bundle were installed into a throwaway home directory, and every command below
was executed from there.

`./run-e2e.sh` repeats the mechanical part (13 checks, all passing). This page records the
run that used a real spec, and what each check proves.

## What was installed

```text
~/.claude/skills/
├── speckit-constitution/   SKILL.md + lessons.md
├── speckit-specify/        SKILL.md + lessons.md
├── speckit-clarify/
├── speckit-plan/
├── speckit-tasks/
├── speckit-analyze/
├── speckit-checklist/
├── speckit-implement/
├── speckit-converge/
└── specpilot-core/         scripts, templates, extensions (no SKILL.md)
```

`sp2-install.sh --claude --project <dir>` wrote all ten folders and bootstrapped `.specify/`
in the project. The reinstall path was exercised too: a hand-edited `speckit-plan/SKILL.md`
was replaced by the next install, and a stale bundle cannot survive because
`specpilot-core` is removed and copied fresh each time.

## The stage that was run end to end

`/speckit-specify`, followed exactly as its own `SKILL.md` says, on a fresh project:

| Step | Command | Result |
| --- | --- | --- |
| 1. Bootstrap | `python3 <skills>/specpilot-core/scripts/sp_init.py --project .` | `.specify/` created, `ready`, constitution seeded from the template |
| 2. Resolve the page template | `python3 <skills>/specpilot-core/scripts/python/resolve_template.py spec-template --json` | `TEMPLATE_CONTENT`, 4556 characters, with the four mandatory sections |
| 3. Write the spec | `specs/001-tag-filtering/spec.md` | 2 user stories, 5 FRs, 3 SCs, 4 edge cases, assumptions |
| 4. Persist the feature | `.specify/feature.json` | `{"feature_directory": "specs/001-tag-filtering"}` |
| 5. Quality checklist | `specs/001-tag-filtering/checklists/requirements.md` | 15/15 after answering the one real ambiguity (two tags are OR, not AND) |
| 6. Verify the paths | `check_prerequisites.py --json --paths-only` | `FEATURE_SPEC` resolves to the file just written |

## The link to the next stage

`/speckit-converge` and `/speckit-implement` were run before a plan existed, on purpose:

```console
$ check_prerequisites.py --json --require-tasks --include-tasks
ERROR: plan.md not found in specs/001-tag-filtering
Run /speckit-plan first to create the implementation plan.
```

That is the pipeline holding: the stage refuses and names the stage that produces its
input, rather than guessing. `/speckit-plan` was then run, and `setup_plan.py` copied the
plan template into place.

## What each check proves

- **Nine skills, one bundle.** The skills directory holds nine `speckit-*` folders and
  `specpilot-core`, and no `SKILL.md` inside the bundle, so it cannot show up as a tenth
  skill in the `/` list.
- **Relative resolution works after installation.** Every `SKILL.md` names
  `../specpilot-core/`, and each path it names exists there. The installed
  `speckit-specify` ran its script from the installed location with no reference back to
  the repository.
- **No drift.** `tools/build_skills.py --check` passes: the nine `SKILL.md` files still
  match the command bodies in `../specpilot/commands/` that they were generated from.
- **`specpilot` v1 untouched.** Its `SKILL.md` still says `name: specpilot` and its
  `commands/` still holds 22 files.

## What is not proven here

- The other eight stages were exercised only through their scripts (constitution template,
  plan setup, prerequisite refusals), not by writing full artifacts for a second feature.
  Their bodies are byte-identical to `specpilot`'s, where all nine were run end to end on a
  real project; the only new surface is the wrapper, which is what these checks cover.
- Installing into an agent other than Claude Code's directory. The installer takes the same
  four destinations as `sp-install.sh`; only `~/.claude/skills` was exercised.
