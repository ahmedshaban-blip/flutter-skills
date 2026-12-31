# Bug Verification: undecodable CSV crashes with a traceback

- **Slug**: `latin1-traceback`
- **Tested**: 2026-12-31
- **Assessment**: ./assessment.md
- **Fix**: ./fix.md
- **Result**: verified

## Summary

The original symptom no longer reproduces: the same latin-1 file now produces a one-line
message on stderr and exit 1, with no traceback. The regression suite passes, and the new
test fails without the fix (checked by reverting the catch in a scratch copy).

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | `PYTHONPATH=src python3 -m csvmd /tmp/latin1.csv` | pass | one-line message, exit 1, zero `Traceback` occurrences |
| New / updated tests | `PYTHONPATH=src python3 -m unittest discover -s tests -t .` | pass | 27 tests, includes `test_undecodable_file_reports_and_exits_one` |
| Regression suite | same command | pass | 26 previous tests still green |
| Lint / type-check | not configured in this project | skipped | no linter in the plan |

## Output Excerpts

```console
$ PYTHONPATH=src python3 -m csvmd /tmp/latin1.csv
csvmd: cannot decode /tmp/latin1.csv as UTF-8 at byte 13
$ echo $?
1

$ PYTHONPATH=src python3 -m unittest discover -s tests -t .
Ran 27 tests in 0.006s
OK
```

## Residual Risks

- Only UTF-8 input is supported. A latin-1 file is now reported, not converted. That is the
  assessment's open question, not a regression.
- The message names the byte offset, which is exact for this file and may confuse a person who
  has never seen one. It is still better than a traceback.

## Recommendation

Close the bug. Verified end-to-end: the listed reproduction was exercised after the fix, the
new test covers it, and the suite is green.
