# Report

Read this when: the audit is ready to write up, or a finding needs its severity, its order, its score or its fix prompt.

## The five fields

Every finding is one line with five fields, in this order:

- **Symptom**: what is wrong, in one sentence, naming the mechanism.
- **User sees**: the moment he notices it with his own eyes, with the trigger. No metric name, no jargon. Example: "opens Settings after a cold start and the screen stays blank for a beat, every time".
- **Cause**: the actual cause in the code, not the area it belongs to.
- **Location**: `file:line`, or the nearest stable location. A finding without one is not a finding.
- **Evidence**: the quoted line, config or command output, or the detection signal. When no number exists, say why.

Severity and status ride on the same line. A security finding also carries its OWASP category ([security.md](security.md)).

## Severity

| Label | Definition |
| --- | --- |
| Critical | A secret or privileged credential in the shipped app, an auth bypass, arbitrary code execution, data loss the user cannot undo, or a release that cannot ship: broken signing, a crash on launch. |
| High | A crash or a broken core flow for some users, tokens or personal data stored insecurely, or a real store rejection risk. |
| Medium | Wrong behavior in an edge case, a missing failure state, an accessibility defect that blocks a control, a real slowdown, or a test gap with a named regression. |
| Low | Maintenance, naming, structure, small UX. Nothing the user feels. |
| Info | An observation that does not establish a defect. |

When a finding sits between two labels, take the lower one and say in the same line what would raise it.

## Order

Heaviest first, across areas, never grouped by area or checklist order. Inside one severity, the finding more users hit, or hit more often, comes first.

## The score

Eight dimensions, weights that add to 10:

| Dimension | Weight |
| --- | --- |
| Correctness | 2.0 |
| Security | 2.0 |
| Performance | 1.5 |
| Release readiness: signing, pipeline, store, data safety | 1.5 |
| Maintainability | 1.0 |
| Code quality | 1.0 |
| Testing | 0.5 |
| Accessibility and localization | 0.5 |

Each dimension starts at 10.0 and its findings deduct from it: Critical 3.0, High 2.0, Medium 1.0, Low 0.4, Info 0. A finding whose status is `likely` or `unverified` deducts half, because the defect is not proven yet. Floor at 0.

Overall = the sum of each dimension's score times its weight, divided by 10, rounded to one decimal.

Worked example. Security 6.0 of 10 and correctness 8.5, performance 7.0, release 9.0, maintainability 6.0, code quality 7.0, testing 5.0, accessibility 9.0. The sum is 6x2 + 8.5x2 + 7x1.5 + 9x1.5 + 6x1 + 7x1 + 5x0.5 + 9x0.5 = 73, so the overall score is 7.3.

| Overall | What it says |
| --- | --- |
| 9.0 and up | Ship-ready. Nothing found here blocks a release. |
| 7.0 to 8.9 | Fix the top five before release; the rest can follow. |
| 5.0 to 6.9 | Fragile. Real work in several dimensions before release. |
| Under 5.0 | Not releasable. Security or structure needs rework first. |

The score never lifts a verdict: one Critical finding keeps the verdict at `FAIL` however high the total is. Every dimension's score is printed with the deductions that produced it, so the number is arithmetic, not a feel.

## Top five

Five lines, or fewer when fewer findings exist, ranked by severity, then by how many users hit it or how often, then by whether it blocks the release. One line each: the finding's number, its location, and the fix in one sentence, the same sentence as its fix prompt. The top five never repeats a full finding; the reader has the list.

## Verdict

| Verdict | When |
| --- | --- |
| PASS | Every applicable case was audited or passed, no Critical or High finding, and nothing unverified could block a release. |
| PASS WITH NON-BLOCKING ISSUES | No Critical or High finding, and the rest are Medium, Low or Info with evidence. |
| BLOCKED | A missing SDK, dependency, device, credential or service stops the conclusion. Name it. |
| FAIL | A Critical or High finding, a failed blocking gate (`analyze` or `test`), or a broken core flow. A failed `format` gate is a Low finding and never decides the verdict on its own. |
| RELEASE NOT RECOMMENDED | An unresolved Critical or High security, privacy, data loss, auth, payment or signing problem. |

Never round BLOCKED or FAIL up to PASS because most checks passed.

## The fix prompt

One per finding, copy-ready and short: four sentences at most, no repeated template. It carries only what the implementing agent cannot look up.

1. `Validate first:` and the one check that proves it, when the status is not `verified`. Omit it when the evidence already proves the defect.
2. The outcome to reach, in one sentence.
3. What to preserve: the project's own architecture, naming and dependency versions.
4. The one command that proves the fix, and the do-not list. Then ask for the changed files, the checks and the result.

```
Fix: <outcome> at <file:line>. Keep the project's own <conventions>. Prove it with <command>. Do not upgrade dependencies, refactor unrelated code, touch git, deploy or use production services; report changed files, checks run and whether it is fixed.
```

Never run a fix prompt. The audit is read-only; the prompt belongs to whoever implements.

## The template

```
# <app> audit, <short sha>
Scope: <areas and platforms> | Blockers: <n>
Verdict: <verdict> | Overall: <x>/10
Findings: <c> critical, <h> high, <m> medium, <l> low, <i> info
1. Symptom: <one sentence> | User sees: <moment and trigger> | Cause: <cause> | Location: <file:line> | Evidence: <quote or signal> | <severity> | <verified|likely|unverified>
   Fix: <one-line prompt>
2. ...
Top five: 1 <finding n> <file:line> <fix>. 2 ... 3 ... 4 ... 5 ...
Scores: correctness <a>/10 x2.0, security <b>/10 x2.0, performance <c>/10 x1.5, release <d>/10 x1.5, maintainability <e>/10 x1.0, code quality <f>/10 x1.0, testing <g>/10 x0.5, accessibility <h>/10 x0.5
Overall: <sum>/10
Not audited: <areas, and why, with `not applicable` for an area this project does not have yet>
Gates: format <pass|fail|blocked, housekeeping>, analyze <pass|fail|blocked, blocking>, tests <...>
Release: <the decision, and the findings that block it>
```

## Self-check before sending

- Every finding has all five fields, a `file:line` and a severity from the table.
- Every "User sees" line is a moment he can picture, with its trigger, and no metric name.
- Nothing is `verified` without evidence observed in this session; the rest say `likely` or `unverified` and carry the check that would settle it.
- Findings are in impact order, not area order, and the top five match the first five by priority.
- Every dimension has a score, its deductions add up to it, and the weights printed are the ones above.
- No fix prompt runs past four sentences, and none repeats the rules above.
- The verdict matches the findings, and every area not audited is named with its reason.
