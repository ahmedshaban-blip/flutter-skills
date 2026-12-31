# Implementation Plan: CSV to Markdown table

**Branch**: `001-csv-to-markdown` | **Date**: 2026-12-31 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command.

## Summary

A small command-line tool that reads a CSV file and prints a GitHub-flavored Markdown
table. The technical approach is a two-layer split: one module turns CSV text into a
`Table` value (header, rows, alignment), a second renders that value as Markdown. The CLI
is a thin argument parser over the two, so every rule in the spec is testable without a
subprocess.

## Technical Context

**Language/Version**: Python 3.9+ (tested on 3.9, 3.10, 3.12)

**Primary Dependencies**: none; standard library only (`csv`, `argparse`, `sys`, `pathlib`)

**Storage**: files in, text out; no database, no state

**Testing**: `unittest`, run with `python3 -m unittest discover -s tests`

**Target Platform**: any OS with Python 3.9+; POSIX shell examples, Windows paths handled by `pathlib`

**Project Type**: single project, CLI

**Performance Goals**: 10,000 rows x 6 columns converted in under one second (SC-001)

**Constraints**: no network, no traceback on malformed input, exit code 1 with a message on stderr

**Scale/Scope**: one feature, six functional requirements, two modules and one CLI entry point

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | How this plan satisfies it |
| --- | --- |
| I. Stdlib Only | `csv` and `argparse` are stdlib. No dependency is added, so Complexity Tracking stays empty. |
| II. Test-Backed Change | Every task that changes behavior names its test file, and the edge cases in the spec each get a test. |
| III. Text In, Text Out | Path or `-` for stdin, table to stdout, errors to stderr, exit codes defined in contracts/cli.md. |

Re-check after Phase 1: still passing. The design added no dependency and no state.

## Project Structure

### Documentation (this feature)

```text
specs/001-csv-to-markdown/
├── plan.md              # this file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/cli.md     # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
src/csvmd/
├── __init__.py
├── table.py             # CSV text -> Table (header, rows, alignment)
├── render.py            # Table -> Markdown text
└── cli.py               # argument parsing, stdin/stdout, exit codes

tests/
├── test_table.py
├── test_render.py
└── test_cli.py
```

**Structure Decision**: single project. The tool is one installable package with a CLI
entry point; `table.py` and `render.py` are pure functions over values, and `cli.py` owns
every side effect (reading the path, writing stdout/stderr, exit codes). That split is
what makes the edge cases testable without spawning a process.

## Complexity Tracking

No violations, so this table stays empty.
