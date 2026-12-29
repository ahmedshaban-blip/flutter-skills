"""semgrep as a second opinion on native code and config.

Semgrep's Dart support is experimental, so this runs the bundled rules over the
Kotlin, Java and Swift the app ships, and nothing else.
"""

import json
import shutil
import subprocess
from pathlib import Path

from catalog import make

RULES = Path(__file__).resolve().parent / "data" / "semgrep-native.yml"

BY_RULE = {
    "securityaudit-cleartext": ("NW-01", "Cleartext traffic enabled in native code"),
    "securityaudit-js-enabled": ("PL-03", "WebView with JavaScript enabled and no host restriction"),
    "securityaudit-log-secret": ("ST-06", "Secret value passed to a native log call"),
}


def findings(project):
    if shutil.which("semgrep") is None or not RULES.exists():
        return []
    targets = [str(path) for path in project.with_suffix(".kt", ".java", ".swift")]
    if not targets:
        return []
    try:
        done = subprocess.run(
            ["semgrep", "--config", str(RULES), "--json", "--quiet"] + targets,
            capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return []
    if not done.stdout.strip():
        return []
    try:
        data = json.loads(done.stdout)
    except ValueError:
        return []

    out = []
    for result in data.get("results", []):
        rule = str(result.get("check_id") or "").split(".")[-1]
        check_id, title = BY_RULE.get(rule, ("NW-01", "semgrep rule %s" % rule))
        path = str(result.get("path") or "?")
        line = int((result.get("start") or {}).get("line") or 0)
        out.append(make(check_id, severity="Medium", confidence="suspected",
                        title=title,
                        note="semgrep matched %s. Read the line and decide." % rule,
                        evidence=[{"file": path, "line": line, "redacted": "semgrep: %s" % rule}]))
    return out
