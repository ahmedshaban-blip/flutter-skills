"""RS-01, RS-02, CD-01: release command, debug artifacts, target SDK."""

import json
import re
from pathlib import Path

from catalog import blocked, make
from parsers import gradle_sdk, manifest_elements
from textutil import redact

BUILD = re.compile(r"flutter\s+build\s+(apk|appbundle|ipa)")
TEST_AD_PUBLISHER = "ca-app-pub-3940256099942544"
BANNER = re.compile(r"debugShowCheckedModeBanner\s*:\s*true")

BASELINE = Path(__file__).resolve().parent / "data" / "baseline.json"


def baseline():
    try:
        return json.loads(BASELINE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def rs01(project):
    out = []
    for path in project.ci_files():
        lines = project.lines(path)
        for number, line in enumerate(lines, 1):
            if not BUILD.search(line):
                continue
            command = line
            index = number
            while command.rstrip().endswith("\\") and index < len(lines):
                command += " " + lines[index].strip()
                index += 1
            missing = [flag for flag in ("--obfuscate", "--split-debug-info") if flag not in command]
            if not missing:
                continue
            out.append(make("RS-01", severity="Medium", confidence="verified",
                            title="Release build without %s" % " and ".join(missing),
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": redact(line, "")}]))
    return out


def rs02(project):
    out = []
    for path in project.manifests():
        rel = project.rel(path)
        if "src/debug" in rel:
            continue
        text = project.text(path)
        for tag, attrs in manifest_elements(text):
            if attrs.get("debuggable") != "true":
                continue
            out.append(make("RS-02", severity="Critical", confidence="verified",
                            title="android:debuggable is true outside a debug source set",
                            evidence=[{"file": rel, "line": _line_of(text, "debuggable"),
                                       "redacted": 'android:debuggable="true"'}]))
    for path in project.dart():
        text = project.text(path)
        if BANNER.search(text):
            out.append(make("RS-02", severity="Low", confidence="verified",
                            title="Debug banner enabled",
                            evidence=[{"file": project.rel(path), "line": _line_of(text, "debugShowCheckedModeBanner"),
                                       "redacted": "debugShowCheckedModeBanner: true"}]))
        if TEST_AD_PUBLISHER in text:
            out.append(make("RS-02", severity="Low", confidence="verified",
                            title="Google test ad unit in the app",
                            evidence=[{"file": project.rel(path), "line": _line_of(text, TEST_AD_PUBLISHER),
                                       "redacted": "ca-app-pub-3940256099942544/***"}]))
    return out


def cd01(project):
    out = []
    data = baseline()
    target_min = data.get("target_sdk_minimum")
    floor = data.get("min_sdk_floor")
    for path in project.gradles():
        values = gradle_sdk(project.text(path))
        target = values.get("target")
        if target is None:
            continue
        if not isinstance(target, int):
            out.append(blocked("CD-01", "targetSdk is %r in %s, so the number comes from the Flutter plugin; "
                                        "read it from the merged manifest or the resolved build" % (target, project.rel(path))))
            continue
        if target_min and target < target_min:
            out.append(make("CD-01", severity="High", confidence="verified",
                            title="targetSdk %d is below the Play requirement of %d" % (target, target_min),
                            note="Baseline source: %s, checked %s" % (data.get("source"), data.get("checked_on")),
                            evidence=[{"file": project.rel(path), "line": _line_of(project.text(path), "targetSdk"),
                                       "redacted": "targetSdkVersion %d" % target}]))
        minimum = values.get("min")
        if floor and isinstance(minimum, int) and minimum < floor:
            out.append(make("CD-01", severity="Low", confidence="verified",
                            title="minSdk %d is below the platform floor of %d" % (minimum, floor),
                            note="Devices below that level no longer receive platform security fixes.",
                            evidence=[{"file": project.rel(path), "line": _line_of(project.text(path), "minSdk"),
                                       "redacted": "minSdkVersion %d" % minimum}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return number
    return 1


RUNNERS = {"RS-01": rs01, "RS-02": rs02, "CD-01": cd01}
