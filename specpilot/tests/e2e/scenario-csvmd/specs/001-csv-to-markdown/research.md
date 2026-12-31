# Phase 0 Research: CSV to Markdown table

## Decisions

### D1: Parse with the `csv` module, not `str.split`
- **Decision**: `csv.reader` on a text stream opened with `encoding="utf-8-sig"`.
- **Rationale**: quoted commas and doubled quotes are the normal case in real exports; `utf-8-sig` strips the BOM in FR-007 for free.
- **Rejected**: `split(",")` (breaks FR-003), `pandas` (violates Principle I).

### D2: Escape pipes by backslash, not HTML entity
- **Decision**: replace `|` with `\|` inside a cell.
- **Rationale**: GitHub renders `\|` as a literal pipe inside a cell; `&#124;` also works but is unreadable in the raw file, and the raw file is what a person edits.
- **Rejected**: HTML entity (worse in source), dropping the cell (data loss).

### D3: Numeric detection for `--align`
- **Decision**: a column is numeric when every non-empty data cell parses as a float; an all-empty column is not numeric.
- **Rationale**: the clarified answer for all-empty columns; `float()` also accepts `1e5`, which people do export.
- **Rejected**: regex-only detection (misses exponents and thousands separators equally badly, with more code).

### D4: Ragged rows print, then fail
- **Decision**: print the table, warn once per ragged row on stderr, exit 1.
- **Rationale**: the clarified answer. A person sees what went wrong and still has the output to inspect.

### D5: Exit codes
- **Decision**: 0 success, 1 malformed input (empty file, ragged row, missing file), 2 bad usage (argparse default).
- **Rationale**: separates "your data is odd" from "your command is wrong", which is what a shell script branches on.

## Open items

None. Both spec ambiguities were resolved in the 2026-12-31 clarification session.
