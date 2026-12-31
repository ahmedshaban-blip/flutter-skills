# Feature Specification: CSV to Markdown table

**Feature Branch**: `001-csv-to-markdown`

**Created**: 2026-12-31

**Status**: Draft

**Input**: User description: "Convert a CSV file into a GitHub-flavored Markdown table, with a dry-run preview and optional column alignment"

## Clarifications

### Session 2026-12-31

- Q: When a row is wider or narrower than the header, should the table still be printed before exiting non-zero? → A: Print the table, warn on stderr, exit 1.
- Q: Should `--align` right-align a column whose data cells are all empty? → A: No. An empty cell is not a number, so the column is left-aligned.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Convert a CSV file to a table (Priority: P1)

A person has a CSV export and needs a Markdown table for a README or a ticket. They run
the tool on the file and get a table on stdout.

**Why this priority**: Without this the tool does nothing. Everything else decorates it.

**Independent Test**: Run the tool on a three-row CSV and confirm the output is a valid
Markdown table with a header row, a separator row and one row per data row.

**Acceptance Scenarios**:

1. **Given** a CSV with a header and two data rows, **When** the tool runs on it, **Then** stdout holds a Markdown table with three body lines and a separator line after the header.
2. **Given** a CSV whose cells contain a comma inside quotes, **When** the tool runs, **Then** that cell stays one cell in the output.
3. **Given** a cell containing a pipe character, **When** the tool runs, **Then** the pipe is escaped so the table does not break.

---

### User Story 2 - Preview before writing (Priority: P2)

A person wants to see the table and a row/column count before they redirect it into a
file, so a wrong delimiter or wrong file does not overwrite anything.

**Why this priority**: It is the guard against the most common mistake, but the tool is
useful without it.

**Independent Test**: Run with `--dry-run` and confirm stdout carries the table plus a
summary line, and that no output file is created.

**Acceptance Scenarios**:

1. **Given** `--dry-run` and an output path, **When** the tool runs, **Then** the file is not written and the summary reports the row and column counts.

---

### User Story 3 - Infer column alignment (Priority: P3)

A person wants numeric columns right-aligned without editing the output by hand.

**Why this priority**: Cosmetic, and the table is already valid without it.

**Independent Test**: Run with `--align` on a CSV with one numeric column and confirm that
column's separator carries a trailing colon.

**Acceptance Scenarios**:

1. **Given** a column whose every data cell parses as a number, **When** `--align` is on, **Then** the separator row marks that column right-aligned and other columns left-aligned.

---

### Edge Cases

- An empty file (zero bytes): exit non-zero with a message, no traceback.
- A header row with no data rows: a valid table with the header and separator only.
- A row with fewer cells than the header: the missing cells are emitted empty, and the tool says so on stderr.
- A row with more cells than the header: extra cells are dropped, and the tool says so on stderr.
- A byte-order mark at the start of the file: stripped, so the first header is not `\ufeffname`.
- Windows line endings: parsed the same as Unix ones.
- A non-existent input path: exit non-zero, name the path.
- A column whose data cells are all empty: not numeric, so `--align` leaves it left-aligned.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The tool MUST read a CSV file given as a positional path, and read stdin when the path is `-`.
- **FR-002**: The tool MUST emit a GitHub-flavored Markdown table: header row, separator row, one line per data row.
- **FR-003**: The tool MUST escape `|` inside a cell, and MUST keep a quoted comma inside one cell.
- **FR-004**: The tool MUST support `--dry-run`, which prints the table plus a summary line of row and column counts and writes no file.
- **FR-005**: The tool MUST support `--align`, which right-aligns a column when every data cell in it parses as a number and left-aligns the rest.
- **FR-006**: The tool MUST exit non-zero with a message on stderr for an empty file, a missing file, or a row wider or narrower than the header, and MUST NOT print a traceback. For a ragged row it MUST still print the table, then the warning, then exit 1.
- **FR-007**: The tool MUST strip a UTF-8 BOM from the first header cell.

### Key Entities

- **Table**: the header cells, the data rows, and the per-column alignment. Built once, rendered once.
- **Row width report**: the columns dropped or filled for a ragged row, reported on stderr.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A 10,000-row, 6-column CSV converts in under one second on a laptop.
- **SC-002**: A person can go from a CSV path to a pasted table in one command, with no edit to the output.
- **SC-003**: Every edge case listed above has a test, and the suite passes on Python 3.9 and 3.12.

## Assumptions

- Input is comma-separated. Other delimiters are out of scope for this feature.
- Output goes to stdout; writing to a file is the shell's job (`>`), except that `--dry-run` must refuse to write when an output path is given.
- Cells are text. Numbers are detected only for alignment, never reformatted.
- The tool is a command-line program, not a library other code imports. The modules stay importable and tested anyway.
