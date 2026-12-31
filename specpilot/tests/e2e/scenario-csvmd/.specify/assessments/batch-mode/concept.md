# Concept: batch mode

**Slug**: `batch-mode`
**Date**: 2026-12-31
**Appetite**: small. One flag and one output rule, no new module.

## Options

### Option A: `--all` on a directory, one combined document
`csvmd data/ --all` prints every table into stdout, each preceded by a `## <file name>`
heading. Redirection writes the document.

- Trade-off: the simplest thing that removes the paste step. Failure isolation needs one
  rule (warn, continue, exit 1).
- Cost: one flag, one loop, one heading rule.

### Option B: `--each`, one output file per input
`csvmd data/ --each --out-dir out/` writes `out/<name>.md` per input.

- Trade-off: better for a docs folder that already has one page per table; worse for the
  "one document" case the idea actually described.
- Cost: more surface: an output directory, a naming rule, a collision rule.

### Option C: change nothing, document the shell loop
Add the loop to the quickstart:

```bash
for f in data/*.csv; do printf '## %s\n\n' "$f"; csvmd "$f"; done > out.md
```

- Trade-off: zero code, but the heading and the failure handling stay the user's problem,
  which is the part that hurts.

## Recommendation

Option A. It matches the stated need, costs one flag, and keeps the existing conversion path
untouched. Option C is the honest fallback if nobody actually has ten files.

## What shape does not decide

Architecture, module layout and tests belong to `/speckit-specify` and `/speckit-plan`. This
page stops at the choice between options.
