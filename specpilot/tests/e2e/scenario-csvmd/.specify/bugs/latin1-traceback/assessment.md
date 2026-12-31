# Bug Assessment: undecodable CSV crashes with a traceback

- **Slug**: `latin1-traceback`
- **Assessed**: 2026-12-31
- **Severity**: high
- **Verdict**: valid

## Report (verbatim or summarized)

A CSV exported from an old spreadsheet is rejected with a full Python traceback instead of a
message. Command:

```console
$ printf 'name,city\nJos\xe9,Cairo\n' > /tmp/latin1.csv
$ python3 -m csvmd /tmp/latin1.csv
```

## Symptom

A `UnicodeDecodeError` traceback is printed, ending with:

```text
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 13: invalid continuation byte
```

The spec's FR-006 says the tool must exit non-zero with a message on stderr and must not print
a traceback for input a person can produce. A latin-1 export is such input.

## Reproduction

1. Write a file with one non-UTF-8 byte: `printf 'name,city\nJos\xe9,Cairo\n' > /tmp/latin1.csv`
2. Run `PYTHONPATH=src python3 -m csvmd /tmp/latin1.csv`
3. Observe: traceback, exit code 1, no readable message.

Reproduced on Python 3.10.12, Linux. Deterministic.

## Suspected Code Paths

- `src/csvmd/cli.py:read_input` opens the file with `encoding="utf-8-sig"`.
- `src/csvmd/cli.py:main` catches `FileNotFoundError` and `EmptyInputError` only. A
  `UnicodeDecodeError` is a `ValueError` subclass and passes through uncaught.
- `src/csvmd/table.py` is not involved: the failure happens before parsing.

## Root Cause Hypothesis

The decoder error is not part of the caught set. The encoding is also hard-coded, so a file
that is not UTF-8 has no supported path at all.

## Proposed Remediation

Two parts, in this order:

1. Catch `UnicodeDecodeError` in `main` and report the path plus the byte offset, exit 1. This
   satisfies FR-006 without deciding the encoding policy.
2. Decide whether a `--encoding` flag belongs in this feature. That is a spec change, not a
   bug fix, so it is out of scope here and recorded under Open Questions.

## Risks & Considerations

- Catching `UnicodeDecodeError` must not swallow a decoder error raised while writing the
  output file. The catch belongs around the read only.
- The message must name the file, or a person with ten files learns nothing.

## Open Questions

- Is a `--encoding` flag wanted (latin-1 in, UTF-8 out)? Needs a spec change and a user answer.
