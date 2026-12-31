---
description: "Task list for CSV to Markdown table"
---

# Tasks: CSV to Markdown table

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md

**Tests**: Required. Constitution Principle II is non-negotiable, so every behavior task names its test.

**Organization**: Grouped by user story, so US1 ships alone as the MVP.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: US1, US2, US3
- Every task names its file paths

## Path Conventions

Single project: `src/csvmd/`, `tests/` at the repository root.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Package skeleton and a test runner that works on day one

- [X] T001 Create `src/csvmd/__init__.py` with the package version, and `src/csvmd/__main__.py` so `python3 -m csvmd` runs the CLI
- [X] T002 Create `tests/` with `tests/test_table.py`, `tests/test_render.py`, `tests/test_cli.py` as empty modules that `unittest discover` picks up

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The value type and the renderer, which every story uses

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Implement `Table` and `RowWidthReport` in `src/csvmd/table.py`: header, normalized rows, per-row width reports, BOM strip (FR-007), and padding/truncation of ragged rows
- [X] T004 [P] Write `tests/test_table.py`: header only, quoted comma, BOM, narrow row, wide row, empty input raises
- [X] T005 Implement `render_markdown` in `src/csvmd/render.py`: header row, separator row, one line per row, `|` escaped as `\|` (FR-002, FR-003)
- [X] T006 [P] Write `tests/test_render.py`: pipe escaping, empty cell, alignment markers left and right

**Checkpoint**: a Table renders to Markdown and the renderer is tested

---

## Phase 3: User Story 1 - Convert a CSV file to a table (Priority: P1) 🎯 MVP

**Goal**: `csvmd data.csv` prints a table

**Independent Test**: run on a three-row CSV, confirm three body lines and a separator

- [X] T007 [US1] Implement `src/csvmd/cli.py`: positional input, `-` for stdin, read with `encoding="utf-8-sig"`, print the rendered table (FR-001)
- [X] T008 [US1] Handle the failure paths in `src/csvmd/cli.py`: missing path, empty file, ragged row. Message on stderr, no traceback, exit 1, table still printed for a ragged row (FR-006)
- [X] T009 [P] [US1] Write `tests/test_cli.py`: happy path, stdin, missing file, empty file, ragged row warns and exits 1

**Checkpoint**: US1 is shippable on its own

---

## Phase 4: User Story 2 - Preview before writing (Priority: P2)

**Goal**: `--dry-run` shows the table and a summary, and writes nothing

**Independent Test**: run with `--dry-run` and `--output`, confirm no file exists afterwards

- [X] T010 [US2] Add `--dry-run` and `--output` to `src/csvmd/cli.py`, with the summary line from contracts/cli.md (FR-004)
- [X] T011 [P] [US2] Write `tests/test_cli.py` cases: dry run writes no file, dry run summary counts, output file written when not dry

---

## Phase 5: User Story 3 - Infer column alignment (Priority: P3)

**Goal**: `--align` right-aligns numeric columns

**Independent Test**: a numeric column carries `---:` in the separator row

- [X] T012 [US3] Implement `compute_alignments` in `src/csvmd/table.py` and wire `--align` in `src/csvmd/cli.py` (FR-005)
- [X] T013 [P] [US3] Write tests: numeric column right, text column left, all-empty column left

---

## Phase 6: Polish

- [X] T014 [P] Run the full suite and the quickstart commands from `quickstart.md`, and fix what fails

## Dependencies

- Phase 2 blocks every story. US2 and US3 depend on US1's CLI, not on each other.

## Implementation Strategy

MVP is Phase 1 to Phase 3. US2 and US3 are additive flags on the same entry point.

## Phase 7: Convergence

- [X] T015 Add `--align` to `src/csvmd/cli.py` and `compute_alignments` to `src/csvmd/table.py` so a column whose every non-empty data cell parses as a number is right-aligned and an all-empty column is not, per FR-005 (missing)
