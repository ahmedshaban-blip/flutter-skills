# Commands

Per command: what it needs first, what it writes, and how it fails. The command file is
the authority; this page is the map.

## Core

### `/speckit-constitution`
- **Needs:** nothing. Runs once per project, and again whenever the principles change.
- **Writes:** `.specify/memory/constitution.md` (overwritten), with a sync impact report
  at the top: version bump, rationale, principles, sections, templates reviewed.
- **Fails when:** the constitution template cannot be resolved. It stops and reports the
  resolution error rather than writing a half-composed file.

### `/speckit-specify`
- **Needs:** the feature description as its argument. `.specify/` bootstrapped.
- **Writes:** `specs/NNN-slug/spec.md`, `specs/NNN-slug/checklists/requirements.md`, and
  `.specify/feature.json`. Directory numbering comes from `.specify/init-options.json`
  (`sequential` by default, `timestamp` optional).
- **Fails when:** no description, or no determinable user scenario. Both are hard errors.
- **Limit worth knowing:** at most 3 `[NEEDS CLARIFICATION]` markers, each with real
  options; everything else is an informed guess recorded under Assumptions.

### `/speckit-clarify`
- **Needs:** `spec.md`. Optional: `checklists/requirements.md`, re-validated afterwards.
- **Writes:** `spec.md`, with each answer encoded into the section it belongs to.
- **Fails when:** the spec is missing. It then points at `/speckit-specify` and stops.

### `/speckit-plan`
- **Needs:** `spec.md`, the constitution.
- **Writes:** `plan.md` (from the plan template, `[DATE]` filled), plus `research.md`,
  `data-model.md`, `contracts/` and `quickstart.md` where they apply.
- **Note:** an existing `plan.md` is not overwritten; the setup script reports it and
  moves on.

### `/speckit-tasks`
- **Needs:** `plan.md`, and the design artifacts when present.
- **Writes:** `tasks.md`, phased, with `T001` ids, explicit file paths, `[P]` for
  parallel-safe tasks and `[USn]` for the story a task serves.
- **Fails when:** `plan.md` is missing.

### `/speckit-analyze`
- **Needs:** `spec.md`, `plan.md`, `tasks.md`.
- **Writes:** nothing. It reports findings with severity and location.
- **Fails when:** any of the three is missing, naming the command that produces it.

### `/speckit-checklist`
- **Needs:** `spec.md`. An optional domain argument, for example "ux" or "security".
- **Writes:** `specs/NNN-slug/checklists/<name>.md`, ids from `CHK001`.
- **Note:** this is a requirements-quality checklist, not a test plan.

### `/speckit-implement`
- **Needs:** `plan.md`, `tasks.md`, and the checklists it reads before starting.
- **Writes:** application code and tests, and `tasks.md` with completed items marked `[X]`.
- **Fails when:** `tasks.md` is missing or incomplete.

### `/speckit-converge`
- **Needs:** `spec.md`, `plan.md`, `tasks.md`, and an `implement` run already behind it.
- **Writes:** `tasks.md` only, appending `## Phase N: Convergence`. Byte-for-byte
  unchanged when nothing is left. It never edits `spec.md`, `plan.md`, or code.
- **Note:** checkbox state is not evidence. It re-checks the code against the intent.

## Git

### `/speckit-git-initialize`
- **Needs:** a directory. Runs `git init` and an initial commit when there is no repo.
- **Writes:** `.git/`, one initial commit.

### `/speckit-git-feature`
- **Needs:** a git repository. An optional short name.
- **Writes:** a new branch, switched to. Numbering from
  `.specify/extensions/git/git-config.yml`, then `init-options.json`, then `sequential`.
- **Note:** branch creation only. The spec directory is `specify`'s job, and the two names
  are independent.

### `/speckit-git-validate`
- **Needs:** a git repository on a branch.
- **Writes:** nothing. Reports whether the branch matches the convention.

### `/speckit-git-remote`
- **Needs:** a git repository.
- **Writes:** nothing. Reports the remote URL, for a later GitHub step.

### `/speckit-git-commit`
- **Needs:** a git repository, and a hook event name.
- **Writes:** one commit, staging everything (`git add .`) when the configured event
  allows it. With `commit_style: conventional` it writes a message file and passes the
  path, never the message inline.
- **Warning:** this stages whatever is in the tree. Do not run it without the user asking.

## Bug

### `/speckit-bug-assess`
- **Needs:** a bug report: pasted text, a URL, or both.
- **Writes:** `.specify/bugs/<slug>/assessment.md` with symptom, suspected root cause,
  severity, verdict and the proposed remediation.
- **Fails when:** the report cannot be understood at all; verdict `invalid`, nothing written.
- **URL policy:** only hosts on its safe list are fetched; anything else is recorded as
  `[UNVERIFIED ...]` and the command continues with the pasted text.

### `/speckit-bug-fix`
- **Needs:** `assessment.md` for the slug.
- **Writes:** the code change, plus `.specify/bugs/<slug>/fix.md`.
- **Fails when:** the assessment is missing, or its verdict is `invalid`.

### `/speckit-bug-test`
- **Needs:** `fix.md` and `assessment.md` for the slug.
- **Writes:** `.specify/bugs/<slug>/test.md` with the result.
- **Rule:** tests alone do not earn `verified` if a listed reproduction was never
  exercised; that is `partial`, stated as such.

## Assess

Stages run in order. Each one reuses the slug from the previous stage in the same session,
confirmed by the file it wrote.

### `/speckit-assess-intake`
- **Writes:** `.specify/assessments/<slug>/intake.md`. Records the idea and where it came
  from, with no judgement yet.

### `/speckit-assess-research`
- **Writes:** `.specify/assessments/<slug>/research.md`. Evidence for and against: prior
  art, user signal, market context. Strength is graded, and `weak`/`unknown` blocks a `go`.

### `/speckit-assess-define`
- **Writes:** `.specify/assessments/<slug>/problem.md`. The problem in the problem space,
  with no solution proposed.

### `/speckit-assess-shape`
- **Writes:** `.specify/assessments/<slug>/concept.md`. Options, appetite, trade-offs.

### `/speckit-assess-decide`
- **Needs:** `problem.md` (mandatory), and `concept.md` for a `go`.
- **Writes:** `.specify/assessments/<slug>/decision.md` with the verdict and, for a `go`,
  the handoff summary that `/speckit-specify` should receive.
- **Rule:** a `go` without a shaped concept is downgraded to `needs-clarification`.

## Slug and path safety

`bug.*` and `assess.*` normalize a slug to `[a-z0-9-]` and refuse to follow a symlink or
write outside the project root. A crafted project cannot redirect their writes. Keep that
behaviour if you ever edit those files.
