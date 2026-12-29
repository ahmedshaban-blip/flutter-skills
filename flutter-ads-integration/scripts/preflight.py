#!/usr/bin/env python3
"""Pre-flight: are the preventions for "the ad does not show" really in the code?

Read-only. It looks at the user's project, not at this skill, and prints one line
per check: PASS, MISSING, NA or MANUAL. A MISSING line means the integration is
not done, whatever the plan says. MANUAL lines are the things no scan can see
(the device, the network's demand) and each one has to be answered in the report.

Usage: python3 scripts/preflight.py [--root PATH]
Exit code 1 when any check is MISSING.
"""

import re
import sys
from pathlib import Path

ROOT = Path(".")
DART = []
MANIFEST = None
PLIST = None
PUBSPEC = None


def load(root):
    global ROOT, MANIFEST, PLIST, PUBSPEC, DART
    ROOT = Path(root).resolve()
    DART = sorted((ROOT / "lib").rglob("*.dart")) if (ROOT / "lib").is_dir() else []
    MANIFEST = ROOT / "android/app/src/main/AndroidManifest.xml"
    PLIST = ROOT / "ios/Runner/Info.plist"
    PUBSPEC = ROOT / "pubspec.yaml"


def text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def where(pattern, flags=0):
    """First file:line in the user's Dart code that matches, or None."""
    for path in DART:
        for number, line in enumerate(text(path).splitlines(), 1):
            if re.search(pattern, line, flags):
                return "%s:%d" % (path.relative_to(ROOT), number)
    return None


def dart():
    return "\n".join(text(path) for path in DART)


def check(result, cid, title, evidence):
    print("%-7s %-4s %s%s" % (result, cid, title, (": " + evidence) if evidence else ""))
    return result == "MISSING"


def code(cid, title, pattern, flags=0, why="the prevention is not in lib/"):
    found = where(pattern, flags)
    return check("PASS" if found else "MISSING", cid, title, found or why)


def absent(cid, title, pattern, flags=0):
    found = where(pattern, flags)
    return check("MISSING" if found else "PASS", cid, title, found or "")


def file_check(cid, title, path, pattern, want_absent=False, na_ok=False):
    if path is None or not path.is_file():
        return check("NA", cid, title, "no such file in this project")
    hit = re.search(pattern, text(path), re.S)
    if want_absent:
        return check("MISSING" if hit else "PASS", cid, title,
                     "%s still sets it" % path.relative_to(ROOT) if hit else "")
    if hit:
        return check("PASS", cid, title, str(path.relative_to(ROOT)))
    return check("NA" if na_ok else "MISSING", cid, title,
                 "%s does not match" % path.relative_to(ROOT))


def main(argv):
    root = "."
    if "--root" in argv:
        root = argv[argv.index("--root") + 1]
    load(root)
    if not DART:
        print("MISSING A0 no Dart code under lib/: point --root at the app")
        return 1
    failed = 0
    # A. code and timing
    failed += code("A1", "a request before readiness is held, not dropped", r"waitUntilReady\(")
    failed += code("A1b", "held requests are replayed when the gate opens", r"\.hold\(|hold\(")
    failed += code("A2", "the screen rebuilds when the ad becomes ready", r"ValueListenableBuilder|revision")
    failed += code("A3", "isReady is checked before every show", r"isReady")
    failed += code("A4", "one method per format", r"showRewarded\(")
    failed += absent("A4b", "no format is routed through another's method", r"showRewarded[^;]*showInterstitial")
    failed += code("A5", "a single-use ad reloads after it closes", r"load\(format, placement\)")
    failed += code("A6", "handles dispose and retries are cancelled", r"disposeAll|timer\.cancel")
    failed += code("A7", "an inline ad box has a floor and is not clipped", r"minHeight|kAdMinBoxHeight")
    failed += code("A11", "the app open listener starts after the first frame", r"addPostFrameCallback")
    # B. IDs and setup
    if re.search(r"PRODUCTION_IDS\s*=\s*\{\s*\}", dart()):
        failed += check("MISSING", "B1", "production unit IDs are filled in",
                        "PRODUCTION_IDS is empty")
    else:
        failed += check("PASS", "B1", "production unit IDs are filled in", where(r"PRODUCTION_IDS"))
    failed += absent("B1b", "no placeholder ID ships", r"XXXX|YOUR_|ca-app-pub-0{10}")
    failed += code("B6", "test mode follows the build type", r"kDebugMode")
    failed += absent("B6b", "test mode is never forced on", r"testMode:\s*true|setTestAdsEnabled\(true\)")
    if "testDeviceIds" in dart() and "kDebugMode" not in dart():
        failed += check("MISSING", "B14", "test devices are debug only", "testDeviceIds with no kDebugMode")
    else:
        failed += check("PASS", "B14", "test devices are debug only", "")
    # E. consent
    failed += code("E1", "consent decides before the SDK is initialized", r"canRequestAds")
    failed += code("E7", "a privacy options entry point exists", r"showPrivacyOptionsForm")
    # G. platform
    failed += file_check("G1", "the manifest carries no taskAffinity", MANIFEST, r"taskAffinity", want_absent=True)
    failed += file_check("G2", "INTERNET permission", MANIFEST, r"android\.permission\.INTERNET")
    failed += file_check("G7", "every component declares android:exported", MANIFEST, r"android:exported")
    failed += file_check("B5", "the app ID is in the manifest or the plist", MANIFEST,
                         r"APPLICATION_ID|GADApplicationIdentifier")
    failed += file_check("G3", "the SKAdNetwork list is present", PLIST, r"SKAdNetworkItems", na_ok=True)
    if PUBSPEC is not None and "startapp_sdk" in text(PUBSPEC):
        failed += file_check("G4", "Start.io has ACCESS_NETWORK_STATE", MANIFEST,
                             r"ACCESS_NETWORK_STATE")
        failed += file_check("F2", "Start.io return and splash ads are off", MANIFEST,
                             r"RETURN_ADS_ENABLED|SPLASH_ADS_ENABLED")
    if PUBSPEC is not None and re.search(r"levelplay|ironsource", text(PUBSPEC), re.I):
        failed += code("H1", "the LevelPlay app key is in the build", r"appKey")
    # C and D. no scan reaches these
    check("MANUAL", "C1", "demand for this format in this region",
          "test ads render means the integration is sound and this is demand")
    check("MANUAL", "C2", "the ad unit is older than an hour, the account is approved", "")
    check("MANUAL", "D1", "no ad blocker and no private DNS filter on the test device", "")
    check("MANUAL", "D2", "no VPN on the test device", "")
    check("MANUAL", "D3", "a real device, not an emulator", "")
    check("MANUAL", "D4", "the device clock is right", "")
    check("MANUAL", "C3", "app-ads.txt is live at the developer website root", "")
    check("MANUAL", "H3", "the ad unit is switched to live", "")
    check("MANUAL", "H4", "the network is activated on both dashboards", "")
    check("MANUAL", "H7", "the integration helper and the test module were run", "")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
