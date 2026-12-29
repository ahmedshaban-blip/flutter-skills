#!/usr/bin/env python3
"""App surface: the ad work is additive, and it reaches the app the way the app works.

The surface is the ad code, the platform files and the manifest, plus pubspec for
the ad packages. A change anywhere else is an error, not a note: it means the
integration edited a flow, a screen's navigation, state or business logic, and a
report cannot undo that. Dependencies the app did not already have are the same
kind of error, except the ad packages themselves.

The three checks it holds are the ones a scan of the ad code alone cannot make:
the call sites must use an access pattern the app already uses (a provider the app
never registered throws before the navigation, and then the ad and the screen are
both lost), the app's own flow must be proven with ads out of the way, and the
diff must not touch anything outside the ad surface.

Usage: python3 scripts/app_surface.py [--root PATH] [--base REF]
Exit code 1 on any finding. Prints lines in the pre-flight's own format.
"""

import re
import subprocess
import sys
from pathlib import Path

SURFACE = (
    r"^lib/ads/",
    r"^android/app/src/main/AndroidManifest\.xml$",
    r"^ios/Runner/Info\.plist$",
    r"^pubspec\.yaml$",
    r"^pubspec\.lock$",
    r"^android/app/build\.gradle",
    r"^ios/Podfile",
)
AD_PACKAGES = (
    "google_mobile_ads", "applovin_max", "unity_ads_plugin", "startapp_sdk",
    "gma_mediation_", "levelplay", "ironsource", "app_tracking_transparency",
)
ADDED = re.compile(r"^\+\s{2}([a-z0-9_]+):")
MANUAL = [
    ("A13", "the app's own action completes when the ad is skipped or fails"),
    ("C1", "demand for this format in this region"),
    ("C2", "the ad unit is older than an hour, the account is approved"),
    ("C3", "app-ads.txt is live at the developer website root"),
    ("D1", "no ad blocker and no private DNS filter on the test device"),
    ("D2", "no VPN on the test device"),
    ("D3", "a real device, not an emulator"),
    ("D4", "the device clock is right"),
    ("H3", "the ad unit is switched to live"),
    ("H4", "the network is activated on both dashboards"),
    ("H7", "the integration helper and the test module were run"),
]
DI = re.compile(r"context\.(?:read|watch)<|Provider\.of<|ref\.(?:read|watch)\(|"
                r"GetIt\.I|Get\.find<|getIt<")
PROOF = re.compile(r"AdCore|adsAllowed|AdSlot")


def check(result, cid, title, evidence=""):
    print("%-7s %-4s %s%s" % (result, cid, title, (": " + evidence) if evidence else ""))
    return result == "MISSING"


def git(root, *args):
    try:
        out = subprocess.run(["git", "-C", str(root)] + list(args),
                             capture_output=True, text=True)
    except OSError:
        return None
    return out.stdout if out.returncode == 0 else None


NOT_A_PACKAGE = {"sdk", "flutter", "assets", "fonts", "uses-material-design"}


def added_packages(diff):
    """Package names added to the pubspec: a two-space key in an added line."""
    found = []
    for line in diff.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        hit = ADDED.match(line)
        if hit and hit.group(1) not in NOT_A_PACKAGE:
            found.append(hit.group(1))
    return found


def access(dart_files, tests, root):
    """A12 and A16: the app's own way in, and a test that proves the flow."""
    texts = {str(p): Path(p).read_text(encoding="utf-8", errors="replace")
             for p in dart_files}
    site_files = [p for p, body in texts.items() if "AdCore" in body or "showRewarded" in body]
    app = set(m.group(0) for p, body in texts.items() if p not in site_files
              for m in DI.finditer(body))
    sites = set(m.group(0) for p in site_files for m in DI.finditer(texts[p]))
    new = sites - app
    failed = check("MISSING" if new else "PASS", "A12",
                   "the call sites follow the app's own access pattern",
                   "uses %s, which the app does not" % ", ".join(sorted(new)) if new else "")
    proof = [str(Path(p).relative_to(root)) for p in tests
             if PROOF.search(Path(p).read_text(encoding="utf-8", errors="replace"))]
    failed += check("PASS" if proof else "MISSING", "A16",
                    "a test proves the flow with ads off and with an ad failing",
                    proof[0] if proof else "no test under test/ reaches the ad core")
    return failed


def run(root, base, dart_files=None, tests=()):
    root = Path(root).resolve()
    failed = 0
    if dart_files is not None:
        failed += access(dart_files, tests, root)
    if git(root, "rev-parse", "--git-dir") is None:
        return failed + check("NA", "A14", "the diff stays inside the ad surface",
                              "not a git repository")
    if git(root, "rev-parse", "--verify", base) is None:
        return failed + check("NA", "A14", "the diff stays inside the ad surface",
                              "no base ref %s" % base)
    names = git(root, "diff", "--name-only", base, "--") or ""
    changed = [name for name in names.split() if name]
    outside = [name for name in changed
               if not any(re.search(pattern, name) for pattern in SURFACE)]
    failed += check("MISSING" if outside else "PASS", "A14",
                   "the diff stays inside the ad surface",
                   ", ".join(outside[:5]) if outside else "%d files, all inside" % len(changed))
    diff = git(root, "diff", base, "--", "pubspec.yaml") or ""
    new = [name for name in added_packages(diff)
           if not name.startswith(AD_PACKAGES)]
    failed += check("MISSING" if new else "PASS", "B15",
                    "no dependency the app did not already have",
                    ", ".join(new) if new else "")
    for cid, title in MANUAL:  # no scan reaches these, so each gets an answer
        check("MANUAL", cid, title)
    return failed


def load(root):
    """The app's Dart and its tests, for the checks that need them."""
    root = Path(root)
    dart = sorted((root / "lib").rglob("*.dart")) if (root / "lib").is_dir() else []
    tests = sorted((root / "test").rglob("*.dart")) if (root / "test").is_dir() else []
    return dart, tests


if __name__ == "__main__":
    root, base = ".", "HEAD"
    if "--root" in sys.argv:
        root = sys.argv[sys.argv.index("--root") + 1]
    if "--base" in sys.argv:
        base = sys.argv[sys.argv.index("--base") + 1]
    dart, tests = load(root)
    sys.exit(1 if run(root, base, dart, tests) else 0)
