"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .render import render_markdown
from .table import EmptyInputError, build_table, compute_alignments


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="csvmd", description="Convert CSV to a Markdown table.")
    parser.add_argument("input", help="CSV file path, or - for stdin")
    parser.add_argument("--dry-run", action="store_true", help="print the table and a summary, write no file")
    parser.add_argument("--output", metavar="PATH", help="write the table to this file instead of stdout")
    parser.add_argument("--align", action="store_true", help="right-align numeric columns")
    return parser


def read_input(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        text = read_input(args.input)
        table = build_table(text)
        if args.align:
            table.alignments = compute_alignments(table)
    except FileNotFoundError:
        print(f"csvmd: no such file: {args.input}", file=sys.stderr)
        return 1
    except EmptyInputError as exc:
        print(f"csvmd: {exc}", file=sys.stderr)
        return 1
    except UnicodeDecodeError as exc:
        print(f"csvmd: cannot decode {args.input} as UTF-8 at byte {exc.start}", file=sys.stderr)
        return 1

    for report in table.widths:
        print(
            f"csvmd: line {report.line} has {report.actual} cells, header has {report.expected} ({report.kind})",
            file=sys.stderr,
        )

    rendered = render_markdown(table)

    if args.dry_run:
        sys.stdout.write(rendered)
        sys.stdout.write(
            f"dry run: {len(table.rows)} rows, {len(table.header)} columns, no file written\n"
        )
        return 1 if table.widths else 0

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
        return 1 if table.widths else 0

    sys.stdout.write(rendered)
    return 1 if table.widths else 0
