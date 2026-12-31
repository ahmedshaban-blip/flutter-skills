# CLI contract

## Invocation

```text
csvmd <input> [--dry-run] [--align] [--output PATH]
```

| Argument | Required | Behavior |
| --- | --- | --- |
| `input` | yes | path to a CSV file, or `-` for stdin |
| `--dry-run` | no | print the table and a summary line; write no file |
| `--align` | no | right-align numeric columns |
| `--output` | no | write the table to this path instead of stdout |

## Output

- stdout: the Markdown table. Header row, separator row, one line per data row.
- stdout with `--dry-run`: the table, then one summary line:
  `dry run: N rows, M columns, no file written`.
- stderr: one warning per ragged row, then any error message.
- No traceback, ever, for input a user can produce.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | converted, no problems |
| 1 | malformed or missing input: empty file, missing path, ragged row |
| 2 | usage error from the argument parser |

## Examples

```console
$ printf 'a,b\n1,2\n' | csvmd -
| a | b |
| --- | --- |
| 1 | 2 |

$ csvmd data.csv --dry-run
| a | b |
| --- | --- |
| 1 | 2 |
dry run: 1 rows, 2 columns, no file written
```
