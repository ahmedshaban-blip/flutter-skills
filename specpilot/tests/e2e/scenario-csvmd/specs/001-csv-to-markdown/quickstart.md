# Quickstart

```bash
python3 -m csvmd data.csv                 # table on stdout
python3 -m csvmd data.csv --align         # numeric columns right-aligned
python3 -m csvmd data.csv --dry-run       # table plus a row/column summary
cat data.csv | python3 -m csvmd -         # stdin
python3 -m csvmd data.csv --output out.md # write to a file
```

Tests:

```bash
python3 -m unittest discover -s tests -v
```

Expected failures are part of the contract: an empty file, a missing path, and a ragged
row all print a message on stderr and exit 1, with no traceback.
