# SpecPilot

Spec-driven development as an agent skill: write the specification first, and let the
spec be the thing the plan, the tasks, the code and the convergence check are all measured
against.

This is [github/spec-kit](https://github.com/github/spec-kit) repackaged, not reimplemented.
The 22 command bodies, the page templates and the Python/Bash/PowerShell scripts are
upstream's own, at commit `571736d` (`specify-cli` 1.5.2.dev0). What is new is the wrapper:
`SKILL.md` maps a request to the right command file, `scripts/sp_init.py` creates the
`.specify/` structure a project needs, and `DIFFERENCES.md` lists every deviation.

## Install

The skill is a folder with a `SKILL.md` plus its commands, templates and scripts. Copy the
folder into the skills directory your agent reads, then reload the agent:

| Agent | Where the folder goes |
| --- | --- |
| Claude Code | `~/.claude/skills/specpilot/` |
| OpenCode | `~/.config/opencode/skills/specpilot/` |
| Antigravity | `~/.gemini/config/skills/specpilot/` |
| Codex and the shared directory | `~/.agents/skills/specpilot/` |

Keep the folder name: the commands resolve their scripts relative to the skill directory.

```bash
./sp-install.sh                    # bootstrap ./.specify and copy the skill into the agents found
./sp-install.sh --project ../app   # bootstrap another project
./sp-install.sh --check            # report, write nothing
```

Then, in the project you are working on, either let the skill do it or run it yourself:

```bash
python3 <skill-dir>/scripts/sp_init.py --project .
```

`sp_init.py` writes `.specify/scripts/`, `.specify/templates/`, `.specify/extensions/`,
`.specify/memory/constitution.md`, `.specify/init-options.json` and
`.specify/integration.json`. It never overwrites a constitution you have already written,
and never touches `specs/` or `.specify/feature.json`.

## Use

Say what you want in plain language and the skill routes it, or name a command:

```text
/speckit-constitution  Code quality, testing and maintainability first.
/speckit-specify       Build a CSV to Markdown converter with a dry-run mode.
/speckit-plan          Python 3, stdlib only, one module plus tests.
/speckit-tasks
/speckit-implement
/speckit-converge
```

## The commands

| Command | Writes |
| --- | --- |
| `/speckit-constitution` | `.specify/memory/constitution.md` |
| `/speckit-specify` | `specs/NNN-slug/spec.md`, `checklists/requirements.md`, `.specify/feature.json` |
| `/speckit-clarify` | `spec.md`, with the answers encoded |
| `/speckit-plan` | `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` |
| `/speckit-tasks` | `tasks.md` |
| `/speckit-analyze` | nothing; a graded report |
| `/speckit-checklist` | `checklists/<name>.md` |
| `/speckit-implement` | code, tests, `tasks.md` ticked |
| `/speckit-converge` | `tasks.md`, with a new Convergence phase, or nothing |
| `/speckit-git-initialize` | `.git/`, an initial commit |
| `/speckit-git-feature` | a feature branch |
| `/speckit-git-validate` | nothing; a verdict on the branch name |
| `/speckit-git-remote` | nothing; the remote URL |
| `/speckit-git-commit` | one commit |
| `/speckit-bug-assess` | `.specify/bugs/<slug>/assessment.md` |
| `/speckit-bug-fix` | the fix, `.specify/bugs/<slug>/fix.md` |
| `/speckit-bug-test` | `.specify/bugs/<slug>/test.md` |
| `/speckit-assess-intake` | `.specify/assessments/<slug>/intake.md` |
| `/speckit-assess-research` | `.specify/assessments/<slug>/research.md` |
| `/speckit-assess-define` | `.specify/assessments/<slug>/problem.md` |
| `/speckit-assess-shape` | `.specify/assessments/<slug>/concept.md` |
| `/speckit-assess-decide` | `.specify/assessments/<slug>/decision.md` |

The order, the artifacts and the verdicts: [`references/pipeline.md`](references/pipeline.md).
Per-command prerequisites and failure modes: [`references/commands.md`](references/commands.md).

## Verdicts it will report

`converged` or `tasks_appended` from converge; `verified`, `partial` or `failed` from
bug-test; `go`, `needs-clarification` or `kill` from assess-decide; `CRITICAL`, `HIGH`,
`MEDIUM`, `LOW` from analyze. A `kill` and a `CRITICAL` are results, not failures.

## Requires

- **Python 3.9+**, standard library only, for the scripts.
- A git repository for the `git.*` commands. Everything else works without git.
- Nothing else. No network, no API keys, no package installs.

## Limits

- No CLI. `specify init`, `upgrade`, integration switching, catalog installs and the MCP
  server are out of scope; `DIFFERENCES.md` names each one.
- Bundled extensions are `git`, `bug` and `assess`. `github`, `agent-context` and the
  community catalogs are not included.
- Hooks in `.specify/extensions.yml` are read and obeyed by the agent; there is no hook
  runtime and no `condition` evaluation.
- `implement` writes real code. Read what it wrote before running `converge`, and do not
  let it run on a `tasks.md` that `analyze` graded `CRITICAL` without the user deciding.
- `git.commit` stages everything in the tree. Only run it when the user asked for it.

## Standalone

Yes. Nothing else in this repository has to be installed for it to work, and it does not
assume Flutter or any other framework: it works on any project.

## Provenance

MIT, copyright GitHub, Inc. See [`LICENSE`](LICENSE) and [`UPSTREAM.md`](UPSTREAM.md) for
the exact commit, the files copied and the refresh command.
