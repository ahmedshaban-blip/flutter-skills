# Decision: batch mode

**Slug**: `batch-mode`
**Date**: 2026-12-31
**Verdict**: needs-clarification

## Why not `go`

A `go` requires evidence strength of at least `adequate`. Research graded the evidence
`unknown` for who is affected and how often, and `weak` for prior art, because no source was
fetched and no second request exists. A `go` on that would hand `/speckit-specify` an
unvalidated idea with a recommended design already attached.

## Why not `kill`

The complaint is real to the person who raised it, the cheapest alternative (a shell loop)
has not been tried, and the cost of the smallest option is one flag. Killing an idea because
its evidence is thin, when the build is small, would be as lazy as a `go`.

## What must be answered, and where

| Unknown | Stage to revisit |
| --- | --- |
| A real folder, its file count, and the document it should become | research |
| Whether the shell loop in concept Option C already satisfies the need | define (re-frame the problem if it does) |
| Whether a failure in one file must be isolated from the rest | define |
| Whether one combined document or one file per table is wanted | shape |

## Next step

Answer the four items above, then re-run `/speckit-assess-research` and
`/speckit-assess-decide`. If the loop turns out to be enough, close this assessment as
`kill` with that reason recorded, and add the loop to the quickstart instead.

## What was not written

No specification, no plan, no code. A `needs-clarification` verdict writes nothing outside
this assessment directory.
