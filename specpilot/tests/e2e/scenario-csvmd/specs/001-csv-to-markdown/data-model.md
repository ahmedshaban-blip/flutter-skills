# Data Model: CSV to Markdown table

## Table

| Field | Type | Rules |
| --- | --- | --- |
| `header` | `list[str]` | one cell per column; BOM stripped from the first cell; pipes escaped at render time |
| `rows` | `list[list[str]]` | every row padded or truncated to `len(header)`; the mismatch is recorded in `widths` |
| `alignments` | `list[str]` | one of `left`, `right` per column; computed only when `--align` is on |

Invariants:
- `len(alignments) == len(header)` always.
- Every row in `rows` has exactly `len(header)` cells after normalization.
- An empty `header` means an empty file, which is an error before a `Table` is built.

## RowWidthReport

| Field | Type | Rules |
| --- | --- | --- |
| `line` | `int` | 1-based line number in the input, counting the header as line 1 |
| `expected` | `int` | `len(header)` |
| `actual` | `int` | cells found on that line |
| `kind` | `str` | `narrow` (cells filled with empty) or `wide` (extra cells dropped) |

A `Table` carries `list[RowWidthReport]`; the CLI prints one warning per entry and sets
the exit code to 1 when the list is not empty.

## Transitions

`CSV text -> Table -> Markdown text`. No state survives a run; nothing is cached.
