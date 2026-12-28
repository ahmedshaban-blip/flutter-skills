---
name: flutter-page-doctor
description: Reviews one Flutter page or widget and then fixes what it finds. Asks review only or review plus fix, then measured or static, traces the page to file:line, and reports findings in a fixed order (performance, layout and design, architecture, clean code) with each one labelled measured or suspected-from-reading, severity defined, a score built from a stated rubric, and a numbered fix plan when asked. Use when reviewing a Flutter screen, widget or page for performance, layout, architecture or clean code, or when a review's findings should be fixed.
---

# Flutter page doctor

One page at a time: trace it, report what is wrong with evidence, fix it only if he asked.

## When to use

- "review this page", "review this widget", "why is this screen slow", "what is wrong with this screen".
- He names a widget or a file and wants it judged, not redesigned.
- A review exists and he wants its findings fixed.

Not this skill: a redesign (flutter-existing-screen-redesign), caching (flutter-caching), motion (flutter-motion-design), a whole app (flutter-app-audit). When the work turns into one of those, say so and stop.

## Non-negotiables

1. **Two questions first, in this order:** review only or review plus fix, then measured or static. Skip one only when his prompt already answers it, and say in one line what you read and from where.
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

- *Review only, or review plus fix?* A prompt that says review, check or "what is wrong" without asking for changes is review only. Fix, repair or improve is review plus fix.
- *Measured or static?* Measured is `flutter run --profile` plus DevTools on a device ([performance.md](references/performance.md)). Static is reading the code. With no device, or if he cannot run it, say so in one line and continue static.

**1. Trace the page.** Find the entry file, then follow it out. Record every hop as `file:line`:

```
rg -n "class .*Page|class .*Screen|class .*View" lib
rg -n "^import" <entry file>
rg -n "Cubit|Bloc|Provider|ref\.watch|setState|ValueNotifier" <feature dir>
rg -n "StreamBuilder|FutureBuilder|StreamSubscription|http\.|dio|supabase|firestore" <feature dir>
```

Six rows, in this order: entry file, imports, child widgets, state and controllers, async, models. Write them to `.agent/page-doctor/<page>.md` and read that file after instead of re-deriving it. Two rounds without a decision means stop and ask him one question.

**2. Find.** Read [review-checks.md](references/review-checks.md) once and work through its areas. Open [patterns.md](references/patterns.md) only for a finding whose fix is not obvious.

**3. Label and score.** Every finding gets a severity from the definitions and a label: `measured` only if a tool produced the number in this session, otherwise `suspected-from-reading`. The score is the rubric's arithmetic over those findings, nothing else.

**4. Fix, only if he chose it.** A numbered plan ordered by severity, one item at a time: change, verify (the project's analyzer and tests, plus a hot reload or screenshot in measured mode), then the next. Stop and report when a fix needs a decision that is his.

**5. Report.** Exactly the template in [report.md](references/report.md). Short, `file:line` over code, before and after only for the top three fixes.

## Routing

| What you need | Read | Cost |
| --- | --- | --- |
| What to look for in each area | [review-checks.md](references/review-checks.md) | ≈1.4k |
| Profile run, DevTools, rebuild stats, frame times | [performance.md](references/performance.md) | ≈0.7k |
| The usual fix for a finding, as prose | [patterns.md](references/patterns.md) | ≈0.8k |
| Severity, the score rubric, the report template | [report.md](references/report.md) | ≈1.0k |

A review run is this file, `review-checks.md` and `report.md`: about 3.5k tokens. `performance.md` is added only in measured mode, `patterns.md` only when a fix is not obvious. All four are about 3.9k, so they are never all opened at once.

## Cheap by design

1. The trace is written once to `.agent/page-doctor/<page>.md` and read from there.
2. The checks live in one reference, not repeated per area.
3. `rg` for call sites, not whole files.
4. At most one short snippet per reference. The report carries before and after only for the top three fixes.
5. No restating the code, and no restating the trace inside the report.
6. Reply in his language; this skill's own text stays in English so it costs less to load.
