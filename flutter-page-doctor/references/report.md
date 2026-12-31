# Report

Read this when: a full report is required in Audit only or Audit then fix, and findings need labels, scores and write-up.

Each finding is one concise line with all five fields: symptom; what the user will notice in plain words, at a concrete moment and with its trigger, without jargon or metric names; actual cause; location; evidence. Order the findings by impact, heaviest first, across all areas, not by checklist order. Keep the user's severity definitions and score arithmetic below unchanged.

## Severity

| Label | Definition |
| --- | --- |
| Critical | A crash, wrong data, or a screen the user cannot use. |
| High | A visible break, or a real slowdown on a path the user takes often. |
| Medium | It works, but it costs frames or maintenance. |
| Low | Style, naming, structure. Nothing the user can feel. |

Label from the definition, not from how it feels. If you cannot say in one sentence what the user loses, it is Low. When a finding sits between two labels, use the lower one and say in the same line what would raise it.

## The score

Five areas, weights that add to 10:

| Area | Weight |
| --- | --- |
| Performance | 3.0 |
| Layout and design | 2.5 |
| Architecture and state | 2.0 |
| Accessibility and focus | 1.5 |
| Clean code | 1.0 |

Each finding deducts from the weight of its area: Critical 1.0, High 0.5, Medium 0.2, Low 0.1. A `suspected-from-reading` finding deducts half: Critical 0.5, High 0.25, Medium 0.1, Low 0.05.

Area score is its weight minus its deductions, floored at 0. Total is the five area scores added, rounded to one decimal.

| Total | What it says |
| --- | --- |
| 9.0 and up | Solid. Nothing here blocks shipping. |
| 7.0 to 8.9 | Needs work. Fixable without restructuring. |
| 5.0 to 6.9 | Fragile. Several areas need real changes. |
| Under 5.0 | The page's structure needs rework before the fixes make sense. |

Worked example: performance, weight 3.0, with one High and two Medium suspected findings. Deductions 0.5 + 0.1 + 0.1 = 0.7, so performance scores 2.3 of 3.0. The report prints that line, not only the total.

A score without this arithmetic is not allowed. If the findings do not fit the table, the findings are wrong, not the table.

## Localization is a choice

Hardcoded strings and locale problems are not findings in the list. They get one block of their own:

- what you would change, file by file, and how (the project's own localization setup, not a new one),
- what it costs: the files touched, the translations that would need a speaker, the risk to the current screens,
- the option to leave the project exactly as it is,
- a line for his answer, which you record and do not fill in yourself.

When every string on the page already comes from the project's own localization, there is no choice to offer: write `Localization: not an issue here` in the template line and ask nothing. A question whose answer cannot change anything is not asked.

Never fix localization unasked. Localization does not lower the score unless the same problem also breaks a screen for a real locale, and then the finding is a layout or correctness finding that says so in its own line.

## The line count

The number comes from a command, never from reading the file:

```bash
awk '/Widget build\(BuildContext context\) \{/{start=NR} start && /^  \}$/{print NR-start+1; exit}' <file>
```

## The template

Fixed field order for each finding, and impact order across findings. One line per finding; no area grouping. No code blocks, except before and after for the top three fixes, four lines each.

```
# <Page> audit, <measured|static>
Read: <n> files, entry <file>:<line>.
Findings: <c> critical, <h> high, <m> medium, <l> low.
Longest build method: <n> lines (flag at 60), counted with the command below.
1. Symptom: <what it is> | User sees: <plain words, concrete moment and trigger> | Cause: <actual cause> | Location: <file:line or component, hook, query or effect> | Evidence: <measured: tool, interaction, number, device/build | suspected-from-reading: why no number exists> | <severity> | <measured|suspected-from-reading>
2. Symptom: ... | User sees: ... | Cause: ... | Location: ... | Evidence: ... | <severity> | <measured|suspected-from-reading>
Score: <x>/10 | performance <a>/3.0, layout <b>/2.5, architecture <c>/2.0, accessibility <d>/1.5, clean <e>/1.0
Localization: <offered, his answer> or <not an issue here, nothing outside the project's own localization>.
Top three: 1 <file>:<line> <fix>. 2 <file>:<line> <fix>. 3 <file>:<line> <fix>.
Next: <the first thing to do, or the numbered plan if he chose fix>.
```

## Self-check before sending

- Every finding has the five fields, a severity from the table, and one `measured` or `suspected-from-reading` label. The user-visible field is plain language with a concrete trigger; evidence includes the measurement or why no number exists.
- Nothing is called `measured` in static mode, and every `measured` finding names tool, interaction, number and device.
- Findings are ordered by impact, heaviest first, regardless of area or checklist order.
- The score line's areas add up to the stated total.
- The longest `build()` method is stated, the number came from the command above, and the flag is 60 lines, the same number as in `review-checks.md`.
- Every fix was re-read against `review-checks.md`, and no fix moved state out of the project's state class into a widget.
- Localization appears as a choice with an answer line, or as "not an issue here".
- The report stays inside the traced subtree, and does not restate code the reader can open.
