# The pipeline

One pass, in order, with the artifact each step writes. `constitution` runs once per
project; the rest run once per feature.

```text
constitution ─────────────► .specify/memory/constitution.md   (once per project)
      │
specify ──► specs/NNN-slug/spec.md + checklists/requirements.md + .specify/feature.json
      │
clarify ──► spec.md rewritten with the answers (optional, when questions remain)
      │
plan ─────► plan.md, research.md, data-model.md, contracts/, quickstart.md
      │
tasks ────► tasks.md  (phases, T001-style ids, file paths, [P] and [USn] markers)
      │
analyze ──► a report in the session; writes no artifact
      │
implement ► code, tests, tasks ticked [X]
      │
converge ─► tasks.md with a new "## Phase N: Convergence" section, or nothing at all
```

## What each artifact is for

| Artifact | Owner command | Used by |
| --- | --- | --- |
| `.specify/memory/constitution.md` | `constitution` | every other command, as the binding constraint |
| `specs/NNN-slug/spec.md` | `specify`, `clarify` | `plan`, `analyze`, `converge`, `checklist` |
| `specs/NNN-slug/checklists/requirements.md` | `specify` (maintained by `clarify`) | `implement` reads it before starting |
| `specs/NNN-slug/plan.md` | `plan` | `tasks`, `analyze`, `implement`, `converge` |
| `specs/NNN-slug/research.md`, `data-model.md`, `contracts/`, `quickstart.md` | `plan` | `tasks`, `analyze` when present |
| `specs/NNN-slug/tasks.md` | `tasks`, `converge` (append only) | `analyze`, `implement` |
| `.specify/feature.json` | `specify` | every script, to find the feature without guessing a branch |
| `.specify/bugs/<slug>/assessment.md` | `bug.assess` | `bug.fix`, `bug.test` |
| `.specify/bugs/<slug>/fix.md` | `bug.fix` | `bug.test` |
| `.specify/bugs/<slug>/test.md` | `bug.test` | the user, and any hook |
| `.specify/assessments/<slug>/intake.md` | `assess.intake` | `assess.research`, `assess.define` |
| `.specify/assessments/<slug>/research.md` | `assess.research` | `assess.define`, `assess.decide` |
| `.specify/assessments/<slug>/problem.md` | `assess.define` | `assess.shape`, `assess.decide` |
| `.specify/assessments/<slug>/concept.md` | `assess.shape` | `assess.decide` |
| `.specify/assessments/<slug>/decision.md` | `assess.decide` | the user; a `go` hands off to `specify` |

## Verdict values

| Command | Values | Meaning |
| --- | --- | --- |
| `converge` | `converged` | the code satisfies spec, plan and tasks; `tasks.md` not touched |
| `converge` | `tasks_appended` | remaining work appended as a new phase; run `implement` again |
| `bug.assess` | `invalid` | not a bug, or not intelligible; no assessment written |
| `bug.assess` | valid / `likely valid, needs reproduction` | the triage outcome, with severity |
| `bug.test` | `verified` | the original symptom no longer reproduces and the checks pass |
| `bug.test` | `partial` | the fix helps but a stated reproduction was not exercised |
| `bug.test` | `failed` | the symptom still reproduces or checks fail |
| `assess.decide` | `go` | worth specifying; hands off to `/speckit-specify` |
| `assess.decide` | `needs-clarification` | promising but blocked on named unknowns |
| `assess.decide` | `kill` | not worth building now, with the reason recorded |
| `analyze` | `CRITICAL` / `HIGH` / `MEDIUM` / `LOW` | finding severity; `CRITICAL` blocks `implement` |

## Extension hooks

Every command checks `.specify/extensions.yml` before and after it runs. With no such
file, all of that is skipped silently, which is the default in a fresh project.

When the file exists, read it and follow the command's own hook section: hooks with
`enabled: false` are skipped, hooks without an `enabled` field are enabled, a hook with a
non-empty `condition` is left for the HookExecutor and not evaluated by the agent, an
optional hook is printed for the user to run, and a mandatory hook (`optional: false`)
must actually be run before the command continues. The `git` extension's commands are
bundled here, so a hook such as `before_specify -> speckit.git.feature` is runnable.

A minimal file that wires branch creation before `specify` and a commit after each phase:

```yaml
hooks:
  before_specify:
    - extension: git
      command: speckit.git.feature
      optional: false
  after_implement:
    - extension: git
      command: speckit.git.commit
      optional: true
      prompt: "Commit the implementation?"
```

## Resuming

`.specify/feature.json` names the active feature. A command that needs it and finds it
missing stops and says which command to run, rather than guessing a directory from the
branch name. To work on a different feature, set `SPECIFY_FEATURE_DIRECTORY` for that
invocation, or re-run `specify` for the new one.
