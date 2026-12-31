---
name: specpilot
description: "Spec-driven development with a written spec as the source of truth: a project constitution, then spec, clarify, plan, tasks, analyze, checklist, implement and converge, plus bug triage (assess, fix, verify) and idea assessment (intake, research, define, shape, go/needs-clarification/kill). Use when the user wants a feature built from a specification rather than straight from code, asks for spec-driven development, a constitution, a spec/plan/tasks breakdown, a consistency analysis across those artifacts, a convergence check of code against the spec, a bug assessed and fixed with a verification report, or an idea assessed before it is built. The command vocabulary is /speckit-specify, /speckit-plan, /speckit-tasks, /speckit-implement, /speckit-converge and the rest of the spec-kit set."
---

# SpecPilot
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

Spec-driven development, packaged as a skill. The command logic, page templates and
scripts are [github/spec-kit](https://github.com/github/spec-kit)'s own (see
[UPSTREAM.md](UPSTREAM.md) for the commit); this skill supplies the packaging layer:
where the files live, how a command is invoked, and the one bootstrap step. Nothing in
a command body was rewritten by hand.

## Step 0: the project needs `.specify/`

Before the first command in a project, check for `.specify/templates/spec-template.md`.
If it is missing, create it:

```bash
python3 <skill-dir>/scripts/sp_init.py --project <project-root>
```

`--check` reports what is missing without writing; `--json` gives machine output. It is
idempotent, refreshes the bundled scripts and templates, and never touches `specs/`,
`.specify/feature.json`, or an existing constitution. Say which paths it wrote, and stop
if it exits non-zero.

## Invoke a command

1. Match the request to a command in the table below.
2. Read `commands/<file>.md` in full and follow it. That file is the command. Do not
   summarize it from memory or improvise the artifacts it defines.
3. `$ARGUMENTS` means the text the user gave with the request, verbatim. An empty
   argument is not a reason to ask again when the conversation already carries it.
4. Run every script the command names from the project root, with `python3` on
   macOS/Linux and `python` on Windows. Each command keeps spec-kit's `scripts:`
   frontmatter, so the PowerShell twin with `-Json` flags is listed there for Windows.
5. The command's Pre-Execution and Post-Execution hook sections apply only when
   `.specify/extensions.yml` exists. Read them; skip them silently when the file does not.
6. Report what the command's own Completion Report section asks for, including the paths
   it wrote and the verdict. Do not add a verdict the command does not define.

## Commands

| Command | File | What it does |
| --- | --- | --- |
| `/speckit-constitution` | `commands/constitution.md` | Create or update `.specify/memory/constitution.md` from principle input |
| `/speckit-specify` | `commands/specify.md` | Turn a feature description into `specs/NNN-slug/spec.md` plus its quality checklist |
| `/speckit-clarify` | `commands/clarify.md` | Ask up to 5 targeted questions and encode the answers into the spec |
| `/speckit-plan` | `commands/plan.md` | Generate `plan.md` and the design artifacts from the spec and constitution |
| `/speckit-tasks` | `commands/tasks.md` | Generate a dependency-ordered `tasks.md` |
| `/speckit-analyze` | `commands/analyze.md` | Read-only consistency and quality analysis across spec, plan and tasks |
| `/speckit-checklist` | `commands/checklist.md` | Generate a custom requirements-quality checklist for the feature |
| `/speckit-implement` | `commands/implement.md` | Execute `tasks.md` and tick the tasks off |
| `/speckit-converge` | `commands/converge.md` | Compare the code against spec, plan and tasks, and append what is still unbuilt |
| `/speckit-git-initialize` | `commands/git.initialize.md` | Initialize a git repository with an initial commit |
| `/speckit-git-feature` | `commands/git.feature.md` | Create the feature branch with sequential or timestamp numbering |
| `/speckit-git-validate` | `commands/git.validate.md` | Check the current branch against the naming convention |
| `/speckit-git-remote` | `commands/git.remote.md` | Detect the git remote URL |
| `/speckit-git-commit` | `commands/git.commit.md` | Commit outstanding changes for a hook event |
| `/speckit-bug-assess` | `commands/bug.assess.md` | Triage a bug report into `.specify/bugs/<slug>/assessment.md` |
| `/speckit-bug-fix` | `commands/bug.fix.md` | Apply the assessed fix and write `fix.md` |
| `/speckit-bug-test` | `commands/bug.test.md` | Verify the fix and write `test.md` with a result |
| `/speckit-assess-intake` | `commands/assess.intake.md` | Capture a raw idea at `.specify/assessments/<slug>/intake.md` |
| `/speckit-assess-research` | `commands/assess.research.md` | Gather the evidence for or against the idea |
| `/speckit-assess-define` | `commands/assess.define.md` | State the problem precisely, with no solution yet |
| `/speckit-assess-shape` | `commands/assess.shape.md` | Shape the concept, its options and their trade-offs |
| `/speckit-assess-decide` | `commands/assess.decide.md` | Apply the go / needs-clarification / kill gate |

## Routing a request that names no command

| The user says | Run |
| --- | --- |
| "build X", "add X", "make a spec for X" | `specify`, then `clarify` if the spec has open questions, then `plan`, `tasks`, `implement` |
| "plan this", "how should we build it" with a spec already written | `plan` |
| "break it into tasks", "what are the steps" | `tasks` |
| "check these documents agree", "is anything inconsistent" | `analyze` |
| "make a checklist for X", "review the requirements quality" | `checklist` |
| "build it", "start implementing" | `implement` |
| "did we actually build everything", "is it done", "check against the spec" | `converge` |
| "set the project rules", "house style", "principles" | `constitution` |
| a bug report, stack trace, or failing behavior | `bug.assess`, then `bug.fix`, then `bug.test` |
| "is this idea worth building", "should we do X" | `assess.intake`, `assess.research`, `assess.define`, `assess.shape`, `assess.decide` |
| "branch for this feature", "start a feature branch" | `git.feature` |

The full order, the artifact each step writes and the verdict it can return:
[references/pipeline.md](references/pipeline.md). Per-command inputs, prerequisites and
failure modes: [references/commands.md](references/commands.md).

## What the commands leave behind

Everything lands under the project, at the paths spec-kit uses:

```text
.specify/
  memory/constitution.md          project principles and governance
  feature.json                    the active feature directory
  templates/                      spec, plan, tasks, checklist, constitution templates
  scripts/{python,bash,powershell}/
  extensions/{git,bug,assess}/    commands' scripts and config
  bugs/<slug>/{assessment,fix,test}.md
  assessments/<slug>/{intake,research,problem,concept,decision}.md
specs/NNN-slug/
  spec.md  plan.md  tasks.md  research.md  data-model.md  quickstart.md
  contracts/  checklists/
```

## Verdicts

Keep the command's own words. Do not invent a softer one.

- `converge`: `converged` (nothing left, `tasks.md` untouched) or `tasks_appended` (a new
  `## Phase N: Convergence` section was appended).
- `bug.assess`: `invalid`, valid, or `likely valid, needs reproduction`.
- `bug.test`: `verified`, `partial`, or `failed`.
- `assess.decide`: `go`, `needs-clarification`, or `kill`. A `kill` is a result, not a failure.
- `analyze`: findings graded `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.

## Rules

- One feature per `specify`. One command at a time, and read what it wrote before the next.
- `analyze` and `converge` are read-only on `spec.md` and `plan.md`; `converge` only
  appends to `tasks.md`, and leaves it byte-for-byte unchanged when the code converges.
- The constitution outranks convenience: a conflict with a MUST principle is `CRITICAL`.
- Do not run `implement` on a `tasks.md` that `analyze` reported `CRITICAL` findings for
  until the user decides.
- Specs describe what and why. If a spec starts naming frameworks or file layouts, the
  `specify` command's own rules are being broken.
- `git.commit` stages everything it finds (`git add .`). Run it only when the user asked
  for the commit, or a hook they configured asks for it.
- Report every path written. A path the user cannot find is a path that was not delivered.

## What this skill does not do

`specify init`, `specify upgrade`, the integration switcher, extension/preset/bundle/
workflow installs from a catalog, and the MCP server are not here. Bootstrap is
`sp_init.py`; everything else those subcommands manage is out of scope, and
[DIFFERENCES.md](DIFFERENCES.md) lists it line by line.
