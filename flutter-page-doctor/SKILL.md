---
name: flutter-page-doctor
description: "Reviews one Flutter page or widget in one of three modes: audit only, fix only, or audit then fix (the default and recommendation). Always asks the mode first, even when the prompt implies one, then asks measured or static. Traces the page to file:line and, when the chosen mode includes an audit, reports findings ordered by impact with five fields, a severity, a measured or suspected-from-reading label, and a score built from the stated rubric. Use when reviewing a Flutter screen, widget or page for performance, layout, architecture or clean code, or when known findings should be fixed."
---

# Flutter page doctor
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

One page at a time: trace it, report what is wrong with evidence, fix it only if he asked.

## When to use

- "review this page", "review this widget", "why is this screen slow", "what is wrong with this screen".
- He names a widget or a file and wants it judged, not redesigned.
- A review exists and he wants its findings fixed.

Not this skill: a redesign, caching (flutter-caching), motion (flutter-motion-design), a whole app (flutter-app-audit). When the work turns into one of those, say so and stop.

## Non-negotiables

1. **Ask the two questions first, in this order:** always ask the work-mode question first, even when his prompt implies a mode; then ask measured or static. The work-mode choices are Audit only, Fix only, and Audit then fix (the default and recommendation). If he answers "the default" or "default," choose Audit then fix without asking again. For measured or static, skip it only when his prompt already answers it, and say in one line what you read and from where.
2. **No findings before the trace.** A finding without `file:line` is not a finding.
3. **Every finding carries** `file:line`, why it matters, and one label: `measured` or `suspected-from-reading`.
4. **In static mode nothing is measured.** No timings, no frame numbers, no rebuild counts. Write "suspected rebuild" and say why no number is available ([performance.md](references/performance.md)).
5. **Severity comes from the definitions,** never from feel ([report.md](references/report.md)).
6. **A score appears only with its arithmetic.** The report prints the per-area table that produced it.
7. **Localization is a choice, not a defect.** Offer it, price it, record his answer, never fix it unasked ([report.md](references/report.md)).
8. **Adapt to the project's architecture.** Name what the project already does; never impose one.
9. **Exploration is bounded.** Two rounds of reading without a decision means stop and ask.
10. **Never ask what the code can answer.**

## Workflow

**0. Ask the two questions.**

- First ask which mode he wants, before tracing or taking any other step. Always show all three choices, even if the prompt hints at one: *Audit only* (full report, no edits); *Fix only* (fix known problems or ones he named, without a full report); *Audit then fix* (the default and recommended choice, full audit and report followed by fixes). If he answers "the default" or "default," run Audit then fix without asking the mode question again.
- Then ask *Measured or static?* Measured is `flutter run --profile` plus DevTools on a device ([performance.md](references/performance.md)). Static is reading the code. With no device, or if he cannot run it, say so in one line and continue static. Skip this second question only if his prompt already answers it, and say in one line what you read and from where. It can never replace or skip the first question.
- When nobody can answer, in an automated or scheduled run, take *Audit then fix* and static, say in one line at the top of the report that the answers were the skill's own, and never put words in his mouth.

**1. Trace the page.** Read the project's own rules first when it has them (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/architecture.md`, or a rules section in `README`) and write down the ones this page must obey: where state lives, the file cap, the layering, what may not be hardcoded. Those rules win over your defaults, and every finding and every fix is judged against them. Then find the entry file and follow it out. Record every hop as `file:line`:

```
rg -n "class .*Page|class .*Screen|class .*View" lib
rg -n "^import" <entry file>
rg -n "Cubit|Bloc|Provider|ref\.watch|setState|ValueNotifier" <feature dir>
rg -n "StreamBuilder|FutureBuilder|StreamSubscription|http\.|dio|supabase|firestore" <feature dir>
```

Six rows, in this order: entry file, imports, child widgets, state and controllers, async, models. Write them to `.agent/page-doctor/<page>.md` and read that file after instead of re-deriving it. `.agent/` is gitignored in the project, and if it is not, add it before the first write. Two rounds without a decision means stop and ask him one question.

**2. Find.** When `.agent/app-audit/` or `.agent/caching/` already holds a report on this page, read it first: one finding per cause, and cite the other report instead of filing the same `file:line` under a second symptom. In Audit only or Audit then fix, read [review-checks.md](references/review-checks.md) once and work through its areas. In Fix only, work only on the named or already-known problem, not the full checklist. Open [patterns.md](references/patterns.md) only for a finding or fix whose solution is not obvious.

**3. Label and score.** In audit modes, every finding gets a severity from the definitions and a label: `measured` only if a tool produced the number in this session, otherwise `suspected-from-reading`. The score is the rubric's arithmetic over those findings, nothing else. Fix only does not produce a full audit score or report.

**4. Follow the chosen mode.** Audit only means the full report and no edits. Fix only means fix only known problems or ones he named, without a full audit or full report. Audit then fix means complete the audit, provide the full report, then execute the fixes without asking him to choose again. In either fixing mode, order a numbered plan by severity and change one item at a time: verify with the project's analyzer and tests, plus a hot reload or screenshot in measured mode, before the next. Stop and report when a fix needs a decision that is his. In static mode a fix that cannot be seen is still provable when a test can assert the property it changes: a `SafeArea` in the tree, a large `textScaler` with no overflow, a `Semantics` label on a control. Write that test. Leave a fix undone only when nothing but a render can settle it, such as contrast or actual pixels, and say in the report which property could not be asserted. A fix that moves app state out of the project's state class and into a widget is not a fix: the clock, the ticker or the flag belongs in the cubit or the controller, and the widget reads it. After the last fix, re-read [review-checks.md](references/review-checks.md) against the changed code, and put any trade-off the fix introduced in one line in the report.

**5. Report.** In an audit mode, use exactly the template in [report.md](references/report.md), with findings ordered by impact, heaviest first. Keep each field short and use `file:line` over code. Before and after only for the top three fixes.

## Routing

| What you need | Read | Cost |
| --- | --- | --- |
| What to look for in each area | [review-checks.md](references/review-checks.md) | ≈1.5k |
| Profile run, DevTools, rebuild stats, frame times | [performance.md](references/performance.md) | ≈0.7k |
| The usual fix for a finding, as prose | [patterns.md](references/patterns.md) | ≈0.8k |
| Severity, the score rubric, the report template, the line-count command | [report.md](references/report.md) | ≈1.3k |

A review run is this file, `review-checks.md` and `report.md`: about 4.7k tokens. `performance.md` is added only in measured mode, `patterns.md` only when a fix is not obvious. All four are about 4.4k, so they are never all opened at once.

## Cheap by design

1. The trace is written once to `.agent/page-doctor/<page>.md` and read from there.
2. The checks live in one reference, not repeated per area.
3. `rg` for call sites, not whole files.
4. At most one short snippet per reference. The report carries before and after only for the top three fixes.
5. No restating the code, and no restating the trace inside the report.
6. Reply in his language; this skill's own text stays in English so it costs less to load.
