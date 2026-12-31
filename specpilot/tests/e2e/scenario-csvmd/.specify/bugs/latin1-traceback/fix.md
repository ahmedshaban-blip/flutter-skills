# Bug Fix: catch the decoder error on read

- **Slug**: `latin1-traceback`
- **Fixed**: 2026-12-31
- **Assessment**: ./assessment.md

## Change

`src/csvmd/cli.py`:

- Import `UnicodeDecodeError` handling in `main` next to the existing catches.
- Report the input path and the offending byte position, then return 1.

The catch wraps the read only, not the output write, per the assessment's risk note.

## Files changed

| File | Change |
| --- | --- |
| `src/csvmd/cli.py` | `except UnicodeDecodeError` branch that names the file and the byte offset |
| `tests/test_cli.py` | `test_undecodable_file_reports_and_exits_one` |

## Deviations from Assessment

None. Part 2 of the proposed remediation (an encoding flag) was deliberately not done: it is a
spec change, and the assessment lists it as an open question.

## Verification done here

```console
$ PYTHONPATH=src python3 -m csvmd /tmp/latin1.csv
csvmd: cannot decode /tmp/latin1.csv as UTF-8 at byte 13
$ echo $?
1
```

Full verification is `/speckit-bug-test`'s job.
