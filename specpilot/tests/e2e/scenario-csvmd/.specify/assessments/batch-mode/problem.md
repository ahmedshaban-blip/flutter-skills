# Problem: a folder of CSV exports, one document to produce

**Slug**: `batch-mode`
**Date**: 2026-12-31

## Who is affected

Someone who exports several CSV files from the same system (one per month, one per region,
one per table) and needs them in a single readable document, usually for a README, a wiki
page or a review.

## What hurts

Producing the document today means running one command per file and pasting the results
together by hand, then adding a heading per file so the reader knows which table is which.
The paste step is where mistakes happen: a table lands under the wrong heading, or one file
is missed entirely.

## Goals

- One command produces one document from a directory of CSV files.
- Every table in that document is labelled with the file it came from.
- A file that fails to convert is named, and does not silently vanish from the document.

## Non-goals

- Recursive directory walking.
- Merging CSV files into one table.
- Watching a directory for changes.

## Success metrics

- A person converts a folder of ten CSVs into one labelled document in one command, and can
  point at every input file in the output.
- A malformed file in the folder is reported by name, and the other nine still convert.

## Assumptions

- Files are comma-separated and share no schema requirement.
- Ordering is alphabetical by file name unless the user says otherwise.
