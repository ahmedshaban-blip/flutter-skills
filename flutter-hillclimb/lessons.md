# Lessons

Append-only. Nothing logged yet; the format and the rules are in [../LESSONS.md](../LESSONS.md).

## 2026-12-31 - setup gate, flutter-hillclimb
- what went wrong: the gate was a wall of prose, and it got sent back to the user rewritten: options merged onto one line, numbering dropped, and "Need from you" style asks attached to steps the agent does itself (capturing, linting, wiring hooks). The user could not tell the three reviewer modes from the three reload methods, and had to read a paragraph to find the one thing that was actually theirs to answer.
- the fix: the gate is now a verbatim template in SKILL.md (`### Send the gate exactly as written`): one numbered option per line, sub-options numbered `6.1`-`8.4`, and a `Need from you:` line only where the answer is the user's. A `### Rules for the gate` section forbids merging, rewording, reordering, dropping numbers and adding options, and a five-item `### Self-check before sending` block runs before the text goes out.
- cause: the skill's rule was wrong
- trigger: every run, before the setup questions are sent and before the first capture.
