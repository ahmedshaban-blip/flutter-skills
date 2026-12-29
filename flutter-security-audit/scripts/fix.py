"""The diff guard: what a fix in audit-then-fix mode is allowed to change.

The skill may change a value, remove a leak, or delete a flag. It may not change
what the app does. This script reads a unified diff and refuses anything that
looks like logic, a dependency, a key, or a file the finding did not name.

    python3 scripts/fix.py --diff fix.patch --root . --file lib/core/api.dart
"""

import argparse
import json
import sys
from pathlib import Path

MAX_CHANGED_LINES = 12
MAX_HUNKS = 2

FORBIDDEN_NAMES = ("pubspec.yaml", "pubspec.lock", "key.properties", ".env",
                   "Podfile", "Podfile.lock")
FORBIDDEN_SUFFIXES = (".jks", ".keystore", ".p12", ".pem", ".key", ".mobileprovision")

LOG_REMOVAL = ("print(", "debugPrint(", "logger.", "developer.log", "log(")
LEAK_REMOVAL = ("Clipboard.setData", "queryParameters[", "addJavaScriptChannel",
                "setFlags", "FLAG_SECURE", "Random()", "AESMode.ecb", "IV.fromUtf8",
                "IV.fromLength", "md5.convert", "sha1.convert")
LOGIC_ADDED = ("if (", "if(", "else", "for (", "for(", "while (", "switch", "try {",
               "catch", "return ", "await ", "setState(", "notifyListeners", "Navigator.",
               "=>", "Future<", "void ", "class ", "import ")


def parse(diff_text):
    """Files, hunks and the changed lines of a unified diff."""
    files = []
    current = None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            path = line[4:].strip()
            path = path[2:] if path.startswith("b/") else path
            current = {"path": path, "added": [], "removed": [], "hunks": 0}
            files.append(current)
            continue
        if current is None:
            continue
        if line.startswith("@@"):
            current["hunks"] += 1
        elif line.startswith("+") and not line.startswith("+++"):
            current["added"].append(line[1:])
        elif line.startswith("-") and not line.startswith("---"):
            current["removed"].append(line[1:])
    return files


def guard(files, root, named_file):
    reasons = []
    if not files:
        return ["the diff changes nothing"]
    if named_file and not any(entry["path"].endswith(named_file) for entry in files):
        reasons.append("the diff does not touch the file the finding names: %s" % named_file)
    for entry in files:
        path = entry["path"]
        name = Path(path).name
        if name in FORBIDDEN_NAMES or path.endswith(FORBIDDEN_SUFFIXES):
            reasons.append("%s is never edited by the skill" % path)
        if not (Path(root) / path).exists():
            reasons.append("%s is not a file in this project" % path)
        changed = len(entry["added"]) + len(entry["removed"])
        if changed > MAX_CHANGED_LINES:
            reasons.append("%s changes %d lines, over the limit of %d" % (path, changed, MAX_CHANGED_LINES))
        if entry["hunks"] > MAX_HUNKS:
            reasons.append("%s has %d hunks, over the limit of %d" % (path, entry["hunks"], MAX_HUNKS))
        if not path.endswith(".dart"):
            continue
        for line in entry["added"]:
            if any(token in line for token in LOGIC_ADDED):
                reasons.append("%s adds a line that changes behaviour: %s" % (path, line.strip()[:80]))
                break
        for line in entry["removed"]:
            if any(token in line for token in LOG_REMOVAL + LEAK_REMOVAL):
                continue
            if line.strip() and not line.strip().startswith("//"):
                reasons.append("%s removes a line that is not a leak: %s" % (path, line.strip()[:80]))
                break
    return reasons


def check(diff_text, root, named_file=None):
    files = parse(diff_text)
    reasons = guard(files, root, named_file)
    return {
        "allowed": not reasons,
        "reasons": reasons,
        "files": [{"path": entry["path"],
                   "changed_lines": len(entry["added"]) + len(entry["removed"]),
                   "hunks": entry["hunks"]} for entry in files],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(prog="fix.py", description="Guard a fix diff before it is applied.")
    parser.add_argument("--diff", required=True, help="path to a unified diff")
    parser.add_argument("--root", default=".", help="project root the diff applies to")
    parser.add_argument("--file", default=None, help="the file the finding names")
    args = parser.parse_args(argv)
    try:
        text = Path(args.diff).read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        print("fix: cannot read the diff: %s" % error, file=sys.stderr)
        return 3
    result = check(text, args.root, args.file)
    print(json.dumps(result, indent=2))
    return 0 if result["allowed"] else 1


if __name__ == "__main__":
    sys.exit(main())
