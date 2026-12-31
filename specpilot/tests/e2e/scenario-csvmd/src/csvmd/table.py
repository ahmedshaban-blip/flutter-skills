"""CSV text to a Table value."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field


class EmptyInputError(ValueError):
    """The input carried no header row."""


@dataclass(frozen=True)
class RowWidthReport:
    line: int
    expected: int
    actual: int
    kind: str


@dataclass
class Table:
    header: list[str]
    rows: list[list[str]]
    widths: list[RowWidthReport] = field(default_factory=list)
    alignments: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.alignments:
            self.alignments = ["left"] * len(self.header)


def build_table(text: str) -> Table:
    """Build a Table from CSV text, normalizing ragged rows."""
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        raise EmptyInputError("input has no header row") from None

    if header:
        header[0] = header[0].lstrip("\ufeff")
    if not header:
        raise EmptyInputError("input has an empty header row")

    rows: list[list[str]] = []
    widths: list[RowWidthReport] = []
    for index, row in enumerate(reader, start=2):
        if not row:
            continue
        if len(row) < len(header):
            widths.append(RowWidthReport(index, len(header), len(row), "narrow"))
            row = row + [""] * (len(header) - len(row))
        elif len(row) > len(header):
            widths.append(RowWidthReport(index, len(header), len(row), "wide"))
            row = row[: len(header)]
        rows.append(list(row))

    return Table(header=header, rows=rows, widths=widths)


def compute_alignments(table: Table) -> list[str]:
    """Right-align a column when every non-empty data cell parses as a number."""
    alignments: list[str] = []
    for index in range(len(table.header)):
        values = [row[index] for row in table.rows if row[index].strip()]
        numeric = bool(values)
        for value in values:
            try:
                float(value)
            except ValueError:
                numeric = False
                break
        alignments.append("right" if numeric else "left")
    return alignments
