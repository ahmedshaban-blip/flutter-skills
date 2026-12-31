"""Table value to Markdown text."""

from __future__ import annotations

from .table import Table


def escape_cell(cell: str) -> str:
    """Keep a pipe inside a cell from breaking the row."""
    return cell.replace("|", "\\|")


def separator(alignments: list[str]) -> str:
    cells = []
    for alignment in alignments:
        cells.append("---:" if alignment == "right" else "---")
    return "| " + " | ".join(cells) + " |"


def render_row(cells: list[str]) -> str:
    return "| " + " | ".join(escape_cell(cell) for cell in cells) + " |"


def render_markdown(table: Table) -> str:
    lines = [render_row(table.header), separator(table.alignments)]
    lines.extend(render_row(row) for row in table.rows)
    return "\n".join(lines) + "\n"
