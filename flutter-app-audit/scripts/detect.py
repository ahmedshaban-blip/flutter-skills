#!/usr/bin/env python3
"""Map a Flutter project in one deterministic pass.

Prints compact JSON: project shape, platforms, flavors, entrypoints, packages,
test layout, localization setup with the keys missing per locale, dependencies
with the version the manifest asks for, assets and fonts, release signals,
secret candidates by location only, per-file audit-area signals, duplicate
blocks and files nothing references. One read per file, standard library only.

Usage: python3 detect.py [--root .] [--out .agent/app-audit/detect.json]
"""

import argparse
import json
import sys
from pathlib import Path

import code_scan
import flutter_project

PLATFORMS = ["android", "ios", "web", "windows", "macos", "linux"]


def build(root):
    spec = flutter_project.pubspec(root / "pubspec.yaml") if (root / "pubspec.yaml").is_file() \
        else flutter_project.pubspec(Path("/nonexistent"))
    darts = code_scan.dart_files(root)
    entrypoints = [str(path.relative_to(root)) for path in sorted((root / "lib").glob("main*.dart"))] \
        if (root / "lib").is_dir() else []
    found = code_scan.signals(root, darts)
    l10n = flutter_project.l10n(root)
    l10n["hardcoded"] = [{"file": item["file"], "count": code_scan.hardcoded_lines(
                                 flutter_project.read(root / item["file"]))}
                         for item in found["files"] if "l10n" in item["areas"]]
    l10n["hardcoded"] = [item for item in l10n["hardcoded"] if item["count"]][:20]
    return {
        "root": str(root),
        "project": {"name": spec["name"], "environment": spec["environment"],
                    "workspace": (root / "melos.yaml").is_file(), "packages": flutter_project.packages(root)},
        "platforms": [name for name in PLATFORMS if (root / name).is_dir()],
        "flavors": code_scan.flavors(root, entrypoints),
        "entrypoints": entrypoints,
        "tests": flutter_project.tests(root),
        "l10n": l10n,
        "dependencies": {"direct": dict(sorted(spec["dependencies"].items())),
                         "dev": dict(sorted(spec["dev_dependencies"].items())),
                         "overrides": dict(sorted(spec["dependency_overrides"].items()))},
        "assets": {"entries": len(spec["assets"]), "fonts": spec["fonts"]},
        "release": code_scan.release(root),
        "signals": found,
        "secrets": code_scan.secrets(root),
        "duplicates": code_scan.duplicates(root, darts),
        "unreferenced": code_scan.unreferenced(root, darts, entrypoints),
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print(json.dumps({"error": "no such root: %s" % args.root}))
        return 1
    text = json.dumps(build(root), separators=(",", ":"), sort_keys=True)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
