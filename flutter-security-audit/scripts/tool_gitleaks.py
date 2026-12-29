"""gitleaks as a second opinion for ST-01 and ST-02.

Absent tool: no findings, and the tools step has already said so. The rule id
and the location are kept; the value never is.
"""

import json
import shutil
import subprocess

from catalog import make


def findings(project):
    if shutil.which("gitleaks") is None:
        return []
    try:
        done = subprocess.run(
            ["gitleaks", "detect", "--no-git", "--report-format", "json",
             "--report-path", "-", "--source", str(project.root)],
            capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.SubprocessError):
        return []
    if not done.stdout.strip():
        return []
    try:
        leaks = json.loads(done.stdout)
    except ValueError:
        return []
    if not isinstance(leaks, list):
        return []

    out = []
    for leak in leaks:
        rule = str(leak.get("RuleID") or "rule")
        path = str(leak.get("File") or "?")
        line = int(leak.get("StartLine") or 0)
        out.append(make("ST-01", severity="High", confidence="suspected",
                        title="gitleaks matched %s" % rule,
                        note="A tool matched this line. Read it and decide; the value is not stored.",
                        evidence=[{"file": path, "line": line, "redacted": "gitleaks: %s" % rule}]))
    return out
