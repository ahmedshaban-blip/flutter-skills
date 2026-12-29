# Gate mode

For CI. No questions, JSON out, an exit code the pipeline reads. The gate never edits anything.

## The command

```bash
python3 scripts/scan.py run --root . --out .security/security-report.json --format both \
  --fail-on critical --profiles MAS-L1,MAS-L2,MAS-R,MAS-P
```

| Flag | Meaning |
| --- | --- |
| `--fail-on critical` | Exit 1 on any Critical. The default. |
| `--fail-on high` | Exit 1 on a Critical or a High. Noisier; a real app will go red on day one. |
| `--fail-on any` | Exit 1 on any finding at all, and on a blocked check. |
| `--fail-on none` | Never fail. For the first week, to see what the project looks like. |
| `--profiles` | Which profiles to judge under. All four by default. |
| `--store-listing` | A path or URL for PV-04. Without it PV-04 is skipped, and the report says so. |
| `--pretty` | Indented JSON. Off by default, because the agent reads this file too. |

Exit codes: `0` nothing at the threshold, `1` threshold met, `2` the audit could not run (no project, unreadable manifest, or nothing in scope could run), `3` bad arguments. A missing tool is not exit 2: it shows as a `blocked` check, so it trips `--fail-on any` and never reaches `PASS`.

A `suspected` finding never trips the gate. A `blocked` check trips `--fail-on any`, because an unknown is not a pass.

## The job

```yaml
name: security
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  audit:
    runs-on: ubuntu-22.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: install the advisory scanner
        run: |
          curl -sSfL https://github.com/google/osv-scanner/releases/latest/download/osv-scanner_linux_amd64 \
            -o /usr/local/bin/osv-scanner
          chmod +x /usr/local/bin/osv-scanner
      - name: SecurityAudit
        run: |
          python3 .agent/skills/flutter-security-audit/scripts/scan.py run \
            --root . --out security-report.json --format json --fail-on critical
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: security-report
          path: security-report.json
```

Two things this job gets right: it installs the advisory scanner before the audit, so CD-03 runs and the verdict is not `BLOCKED` for a missing tool; and it uploads the JSON even when the gate fails, so the failure is readable without re-running anything.

The install line is the tool's own release URL. When it changes, read `https://github.com/google/osv-scanner/releases` and update this job; do not pin a version from memory.

## Reading a red gate

1. Open `security-report.json`. `verdict` is `FAIL` when a Critical or High is at the threshold.
2. `findings` is sorted by severity. Each carries `control`, `maswe`, `top10`, `profile`, `evidence`.
3. A `suspected` finding is not the gate's reason. Check `confidence` before arguing with the build.
4. `BLOCKED` means a check could not run: read `checks[]` for the reason. Install the tool, or pass the input, or accept the gap in writing. It never means the app is fine.

## What the gate does not do

It does not run the app, sign it, or talk to a backend. It reads the project at the commit it was given. A green gate says fifty checks passed on that commit, and nothing more.

## Adopting it on an existing app

`--fail-on none` for the first run, read the report, fix the Criticals, then switch to `--fail-on critical`. A gate that starts red on a project with history gets disabled in a week, and a disabled gate protects nothing.
