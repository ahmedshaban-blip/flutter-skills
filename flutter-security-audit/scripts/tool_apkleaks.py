"""apkleaks as a second opinion on the built artifact.

Only runs when an artifact was named and the tool is installed. Absent tool or
absent artifact: no findings, and the report already says which check needed
what.
"""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from catalog import make


def findings(project):
    artifact = getattr(project, "artifact", None)
    if not artifact or shutil.which("apkleaks") is None:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "apkleaks.json"
        try:
            subprocess.run(["apkleaks", "-f", str(artifact), "-o", str(out_path), "--json"],
                           capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.SubprocessError):
            return []
        if not out_path.exists():
            return []
        try:
            data = json.loads(out_path.read_text(encoding="utf-8", errors="replace"))
        except ValueError:
            return []

    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list):
        return []
    out = []
    for item in results:
        name = str((item or {}).get("name") or "match")
        out.append(make("ST-01", severity="Medium", confidence="suspected",
                        title="apkleaks matched %s in the artifact" % name,
                        note="A tool matched a string in the built artifact. Read it and decide.",
                        evidence=[{"file": str(artifact), "line": 0, "redacted": "apkleaks: %s" % name}]))
    return out
