# Research: batch mode for a directory of CSV files

**Slug**: `batch-mode`
**Date**: 2026-12-31

## Evidence collected

| Question | What we have | Strength |
| --- | --- | --- |
| Who is affected | The author of this project, once, in a conversation. No other request exists in the repo, the issues, or the spec history. | `unknown` |
| How often it happens | No data. No log, no usage count, no ticket. | `unknown` |
| Prior art exists | Command-line tools in this space convert between tabular formats (csvkit) and document formats (pandoc). Whether either already produces a combined Markdown document from a directory was **not fetched or checked in this run**. | `weak` |
| Cost of not building it | A shell loop: `for f in *.csv; do csvmd "$f"; done`. The loop is one line and needs no product change. | observed in the shell, not measured with a user |
| Cost of building it | Not estimated here; shaping is the next stage. | n/a |

## What this evidence does and does not support

- It does **not** support a `go`. There is no user signal beyond one sentence, and the
  cheapest alternative (a shell loop) has not been ruled out.
- It does **not** support a `kill` either: the complaint is plausible and the alternative
  (loop) loses the per-file headings, which may be the actual need.
- Everything above is graded honestly as `unknown` or `weak`; no source was fetched, so
  nothing here is presented as verified fact.

## What would change the picture

1. One real folder and one desired output document.
2. Whether a shell loop already satisfies the need.
3. Whether failure of one file must be isolated.
