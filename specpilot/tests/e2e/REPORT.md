# End-to-end evidence

Every one of the 22 commands was run for real on 2026-12-31 against one sample project, a
small CSV-to-Markdown CLI called `csvmd`. The project lives in
[`scenario-csvmd/`](scenario-csvmd/): its specs, code, tests, bug reports and assessment
records are the artifacts those runs produced, unchanged.

`./run-e2e.sh` re-runs the mechanical part of this (bootstrap, scripts, the sample suite, the
git extension) in a temporary directory: 16 checks, all passing. The agent-judgment part (what
a command writes inside those files) is what this page records.

## Scenarios

| # | Scenario | Commands | Outcome |
| --- | --- | --- | --- |
| A | Core SDD pipeline on `csvmd` | constitution, specify, clarify, plan, tasks, checklist, analyze, implement, converge | both converge verdicts: `tasks_appended`, then `converged` |
| B | A real bug found and fixed | bug.assess, bug.fix, bug.test | `valid` then `verified` |
| C | An idea assessed before building | assess.intake, research, define, shape, decide | `needs-clarification` |
| D | Git workflow | git.initialize, git.feature, git.validate, git.remote, git.commit | branch created, validated, committed |

## Command by command

| Command | What was actually run | Result |
| --- | --- | --- |
| `/speckit-constitution` | `resolve_template.py constitution-template --json`, then the filled constitution written to `.specify/memory/constitution.md` | 52 lines, version 1.0.0, three principles, sync impact report |
| `/speckit-specify` | `resolve_template.py spec-template --json`, `specs/001-csv-to-markdown/spec.md`, `checklists/requirements.md`, `.specify/feature.json` | 3 user stories, 7 FRs, 3 SCs, 7 edge cases; checklist 15/15 |
| `/speckit-clarify` | `check_prerequisites.py --json --paths-only`, two questions asked and answered, answers encoded | `## Clarifications` with 2 Q/A; FR-006 and the edge cases updated; checklist re-validated 13/15 to 15/15 |
| `/speckit-plan` | `setup_plan.py --json` (copied `plan.md` from the template), then plan, research, data-model, contracts, quickstart written | 5 artifacts; Constitution Check gate passes for all 3 principles |
| `/speckit-tasks` | `setup_tasks.py --json`, then `tasks.md` written from the resolved template | 6 phases, T001 to T014, `[P]` and `[USn]` markers, file paths on every task |
| `/speckit-checklist` | `check_prerequisites.py --json --require-spec --template checklist-template`, domain "cli-contract" | `checklists/cli-contract.md`, CHK001 to CHK009 |
| `/speckit-analyze` | `check_prerequisites.py --json --require-spec --require-tasks --include-tasks`, then the three artifacts read and compared | no `CRITICAL`; 1 `MEDIUM` (usage-error exit code in the contract, not in the spec), 2 `LOW`; no file written |
| `/speckit-implement` | the tasks executed: `src/csvmd/{table,render,cli}.py` and three test modules written, `tasks.md` ticked | 12 of 14 tasks done; T012 and T013 (`--align`) deliberately left open so converge had real work to find |
| `/speckit-converge` (first) | artifacts loaded, code inspected (`grep -rn align src/`), findings graded | `tasks_appended`: FR-005 missing, `HIGH`, appended as T015 under `## Phase 7: Convergence` |
| `/speckit-implement` (second) | T012, T013 and T015: `compute_alignments` in `table.py`, `--align` in `cli.py`, 6 new tests | 27 tests pass; `| --- | ---: |` for a numeric column |
| `/speckit-converge` (second) | same assessment against the updated code | `converged`; `tasks.md` md5 unchanged before and after |
| `/speckit-bug-assess` | a latin-1 CSV reproduced a `UnicodeDecodeError` traceback; triaged | `assessment.md`, severity `high`, verdict `valid`, root cause in `cli.py:read_input` |
| `/speckit-bug-fix` | `except UnicodeDecodeError` added around the read only, one test added | `fix.md`; `csvmd: cannot decode /tmp/latin1.csv as UTF-8 at byte 13`, exit 1 |
| `/speckit-bug-test` | the listed reproduction re-run, suite re-run | `test.md`, result `verified`; 0 `Traceback` occurrences, 27 tests pass |
| `/speckit-assess-intake` | the idea "batch mode for a folder" recorded with its source and gaps | `.specify/assessments/batch-mode/intake.md` |
| `/speckit-assess-research` | evidence graded honestly, no source fetched | `research.md`; strength `unknown`/`weak` |
| `/speckit-assess-define` | the problem stated with no solution | `problem.md`; goals, non-goals, 2 success metrics |
| `/speckit-assess-shape` | three options with trade-offs and an appetite | `concept.md`; recommends one combined document |
| `/speckit-assess-decide` | the gate applied against the graded evidence | `decision.md`, verdict `needs-clarification`; four unknowns named with the stage to revisit |
| `/speckit-git-initialize` | `initialize_repo.py --json` | repo created, commit `[Spec Kit] Initial commit` |
| `/speckit-git-feature` | `create_new_feature_branch.py --json --short-name batch-mode`, with `branch_prefix: instinct` | branch `instinct/002-batch-mode`, `FEATURE_NUM` 002 |
| `/speckit-git-validate` | `git rev-parse --abbrev-ref HEAD` and the two patterns from the command | `✓ On feature branch: instinct/002-batch-mode`; warns that `specs/002-*` does not exist yet, which is correct |
| `/speckit-git-remote` | `git remote -v` | "no remote configured", reported without failing |
| `/speckit-git-commit` | `auto_commit.py after_implement` with `auto_commit.after_implement.enabled: true` | commit `[Spec Kit] Implementation progress`; with the shipped default (`false`) it skips, which is what a fresh project gets |

## What this proves and what it does not

- Proves: the bundled scripts run on Python 3.10 with no third-party package, each command's
  artifacts appear at the documented paths, both converge verdicts are reachable, the bug and
  assess pipelines produce their verdict values, and the git extension works against a real
  repository.
- Proves: the command bodies are upstream's. `DIFFERENCES.md` lists the only edits.
- Does not prove: parity of behavior with the `specify` CLI's own init for other agents, the
  extension catalog, presets, bundles and workflows. Those are out of scope and named in
  `DIFFERENCES.md`.
- Clarify's two questions were answered in the same session by the agent standing in for the
  user, because this was a single-session run. In a real session those are the user's answers;
  the command's own rule that it asks at most five still applies.
- `/speckit-analyze` and `/speckit-git-validate` write no artifact by design. Their output is
  recorded in the table above.

## Reproduce

```bash
python3 -m unittest discover -s tests -v     # 22 structural and bootstrap tests
sh tests/e2e/run-e2e.sh                      # 16 end-to-end checks in a temp directory
cd tests/e2e/scenario-csvmd
PYTHONPATH=src python3 -m unittest discover -s tests -t .   # the sample feature's 27 tests
```
