#!/usr/bin/env python3
"""Build the screen and route map in one deterministic pass.

Prints compact JSON: screen name, file, line count, the routes that reach it,
and whether it is an ad candidate. The model reads only the candidates after
this, instead of grepping and opening files to build the same map.

Usage: python3 screen_map.py [--root lib] [--out .ads/screen_map.json]
"""

import argparse
import json
import re
import sys
from pathlib import Path

SCREEN_SUFFIX = re.compile(r"(_screen|_page|_view|_sheet|_dialog)\.dart$")
SKIP_DIRS = {"test", "tests", "integration_test", "l10n", "models", "model", "generated", "gen"}
SKIP_FILES = re.compile(r"(\.g|\.freezed|\.gr|\.mocks|\.config|\.router)\.dart$")
ROUTER_FILES = re.compile(r"(main|app|router|routes|navigation)\.dart$")
ROUTE_PATTERNS = [
    re.compile(r"""['"](/[^'"]*)['"]\s*:\s*[^,}]*?(\w+)\s*\("""),
    re.compile(r"""GoRoute\(\s*path:\s*['"]([^'"]+)['"][^)]*?(\w+)\s*\(""", re.S),
    re.compile(r"""onGenerateRoute[^)]*?['"]([/][^'"]*)['"]"""),
]
NOT_A_SCREEN = re.compile(r"(settings|splash|onboarding|login|sign_?in|sign_?up|register|"
                          r"paywall|error|empty|loading|permission)", re.I)


def walk(root):
    for path in sorted(root.rglob("*.dart")):
        parts = {p.lower() for p in path.relative_to(root).parts[:-1]}
        if parts & SKIP_DIRS:
            continue
        if SKIP_FILES.search(path.name):
            continue
        yield path


def line_count(path):
    data = path.read_bytes()
    return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)


def _key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def routes_from(root):
    """One read per router file, nothing else."""
    found = {}
    for path in walk(root):
        if not ROUTER_FILES.search(path.name):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in ROUTE_PATTERNS:
            for match in pattern.finditer(text):
                groups = [g for g in match.groups() if g]
                if len(groups) < 2:
                    continue
                route, widget = groups[0], groups[-1]
                found.setdefault(_key(widget), []).append(route)
    return found


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="lib")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not root.is_dir():
        print(json.dumps({"error": "no such root: %s" % args.root}))
        return 1

    routes = routes_from(root)
    screens, scanned = [], 0
    for path in walk(root):
        scanned += 1
        if not SCREEN_SUFFIX.search(path.name):
            continue
        name = path.stem
        reached = sorted(set(routes.get(_key(name), [])))
        excluded = bool(NOT_A_SCREEN.search(name))
        screens.append({
            "screen": name,
            "file": str(path),
            "lines": line_count(path),
            "routes": reached,
            "candidate": not excluded,
            "reason": "excluded by name rule" if excluded else ("routed" if reached else "screen file"),
        })

    payload = {"root": str(root), "scanned": scanned, "screens": screens}
    text = json.dumps(payload, separators=(",", ":"))
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
