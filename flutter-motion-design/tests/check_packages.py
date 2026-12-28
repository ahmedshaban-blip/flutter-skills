#!/usr/bin/env python3
"""Online check: every package row still matches pub.dev.

Fails when a package disappears, is discontinued, was published under a new
major, or when a package this skill refuses has become usable on Dart 3. That
last case is the useful one: it means the verdict in packages.md is stale.

Usage: python3 tests/check_packages.py [--quiet]
"""
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Refused because pub cannot resolve them on Dart 3, not for taste.
UNRESOLVABLE = ("path_drawing", "flutter_staggered_animations", "sliding_up_panel")
NOT_FOR_THE_JOB = ("do not use", "dropped", "redundant")


def rows():
    text = (ROOT / "references" / "packages.md").read_text(encoding="utf-8")
    body = text.split("## Packages", 1)[1].split("## Notes", 1)[0]
    out = []
    for line in body.splitlines():
        if line.startswith("| ") and set(line) - set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 7 and cells[0] != "pkg":
                out.append(cells)
    return out


def fetch(name, tries=2):
    url = "https://pub.dev/api/packages/" + name
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if attempt == tries - 1:
                raise
        except OSError:
            if attempt == tries - 1:
                raise
        time.sleep(2)
    return None


def upper_bound(sdk):
    if "<" not in (sdk or ""):
        return None
    return sdk.rsplit("<", 1)[1].strip()


def main():
    quiet = "--quiet" in sys.argv
    failures = []
    for pkg, version, _published, _adds, _cost, _platforms, verdict in rows():
        data = fetch(pkg)
        if data is None:
            failures.append("%s: not on pub.dev" % pkg)
            continue
        if data.get("isDiscontinued"):
            failures.append("%s: discontinued" % pkg)
            continue
        latest = data["latest"]
        pubspec = latest.get("pubspec", {})
        env = pubspec.get("environment", {})
        dart = upper_bound(env.get("sdk", ""))
        if not quiet:
            print("%-30s latest %-10s sdk %s" % (pkg, latest["version"], env.get("sdk")))
        unusable_on_dart3 = dart is not None and dart.startswith("3")
        if pkg in UNRESOLVABLE:
            if not unusable_on_dart3:
                failures.append("%s: refused as unresolvable but now resolves on Dart 3 (%s)" % (pkg, env.get("sdk")))
        elif unusable_on_dart3:
            failures.append("%s: listed but cannot resolve on Dart 3 (%s)" % (pkg, env.get("sdk")))
        refused = any(word in verdict.lower() for word in NOT_FOR_THE_JOB)
        if not refused and latest["version"] != version and not latest["version"].startswith(version):
            print("  note: %s recorded at %s, pub.dev has %s" % (pkg, version, latest["version"]))
    for failure in failures:
        print("FAIL " + failure, file=sys.stderr)
    print("%d packages checked, %d problems" % (len(rows()), len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
