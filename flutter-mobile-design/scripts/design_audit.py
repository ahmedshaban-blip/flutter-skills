#!/usr/bin/env python3
"""The Flutter audit layer: scan the Dart source for what left the theme, audit
the token file, and write one JSON report with a baseline diff.

Nothing here needs a device or a Dart toolchain. The golden tests and the widget
tests are the harness's job; this script is what can be measured from the source.
"""

import argparse
import json
import os
import re
import sys
import time

SCHEMA = "flutter-design-audit/1"
WEIGHT = {"P0": 40, "P1": 15, "P2": 5}
DIMENSIONS = ["design", "content", "ux", "a11y", "code", "performance"]

RULES = [
    ("hex-colour", "P0", "design", re.compile(r"Color\(0x[0-9a-fA-F]{6,8}\)"), "a colour written as a literal instead of a theme token"),
    ("material-colour", "P0", "design", re.compile(r"\bColors\.[a-zA-Z]+(\[\d+\])?"), "a Material colour instead of a semantic token"),
    ("gradient", "P0", "design", re.compile(r"\b(LinearGradient|RadialGradient|SweepGradient)\b"), "a gradient; on a CTA or a headline it is a first-degree tell"),
    ("glass", "P0", "design", re.compile(r"\bBackdropFilter\b|\bImageFilter\.blur\b"), "glassmorphism"),
    ("raw-font-family", "P1", "design", re.compile(r"fontFamily:\s*'"), "a font named in a widget instead of the theme"),
    ("raw-spacing", "P1", "design", re.compile(r"EdgeInsets\.(all|only|symmetric|fromLTRB)\([^)]*\d"), "a spacing number written inline instead of a scale token"),
    ("raw-radius", "P1", "design", re.compile(r"BorderRadius\.circular\(\s*\d"), "a radius written inline instead of a token"),
    ("raw-font-size", "P1", "design", re.compile(r"fontSize:\s*\d"), "a font size written inline instead of the type scale"),
    ("hardcoded-string", "P1", "content", re.compile(r"Text\(\s*'[^']{3,}'"), "a user-facing string in a widget instead of the copy layer"),
    ("lorem", "P0", "content", re.compile(r"lorem ipsum", re.I), "placeholder copy instead of real content"),
]

SOURCE = re.compile(r"\.dart$")
SKIP_DIRS = {".git", ".dart_tool", "build", ".audit"}


def read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read()


def walk(root):
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in sorted(files):
            if SOURCE.search(name):
                out.append(os.path.join(base, name))
    return out


def scan_source(files):
    findings = []
    for path in files:
        for number, line in enumerate(read(path).splitlines(), start=1):
            for rule, severity, dimension, pattern, message in RULES:
                if pattern.search(line):
                    findings.append({
                        "id": "%s:%s:%d" % (rule, path, number),
                        "rule": rule,
                        "severity": severity,
                        "dimension": dimension,
                        "label": "measured",
                        "confidence": "high",
                        "evidence": {"kind": "code", "file": path, "line": number},
                        "message": message,
                    })
    return findings


def _channel(value):
    v = value / 255.0
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def _rgb(hex_value):
    text = str(hex_value).strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c + c for c in text)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        return None
    return [int(text[i:i + 2], 16) for i in (0, 2, 4)]


def luminance(hex_value):
    rgb = _rgb(hex_value)
    if rgb is None:
        return None
    return 0.2126 * _channel(rgb[0]) + 0.7152 * _channel(rgb[1]) + 0.0722 * _channel(rgb[2])


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    if la is None or lb is None:
        return None
    light, dark = max(la, lb), min(la, lb)
    return round((light + 0.05) / (dark + 0.05), 2)


def _px(value):
    text = str(value).strip()
    try:
        return float(text.replace("px", "").replace("dp", ""))
    except ValueError:
        return None


def _finding(rule, severity, dimension, message, where, value=None, file=None, line=None):
    evidence = {"kind": "measure" if file is None else "code", "where": where}
    if file is not None:
        evidence["file"] = file
        evidence["line"] = line
    if value is not None:
        evidence["value"] = value
    return {
        "id": "%s:%s" % (rule, where),
        "rule": rule,
        "severity": severity,
        "dimension": dimension,
        "label": "measured",
        "confidence": "high",
        "evidence": evidence,
        "message": message,
    }


def audit_tokens(tokens, source_text=""):
    findings = []
    colors = tokens.get("colors", {})
    pairs = tokens.get("pairs") or [
        (name, re.sub(r"^on", "", name)[:1].lower() + re.sub(r"^on", "", name)[1:])
        for name in colors if re.match(r"^on[A-Z]", name)
    ]
    for fg, bg in pairs:
        ratio = contrast(colors.get(fg, ""), colors.get(bg, ""))
        if ratio is None:
            findings.append(_finding("pair-unresolved", "P1", "a11y", "%s or %s is not a readable colour" % (fg, bg), "%s/%s" % (fg, bg)))
        elif ratio < 4.5:
            findings.append(_finding("pair-contrast", "P0" if ratio < 3 else "P1", "a11y",
                                     "%s on %s measures %s:1, under WCAG AA 4.5:1" % (fg, bg, ratio), "%s/%s" % (fg, bg), value=ratio))
    for name, value in (tokens.get("space") or {}).items():
        size = _px(value)
        if size is not None and size % 4 != 0:
            findings.append(_finding("spacing-off-grid", "P1", "design", "space.%s is %s, off the 4px grid" % (name, value), "space.%s" % name, value=size))
    radii = {_px(v) for v in (tokens.get("radius") or {}).values() if _px(v) is not None}
    if len(radii) > 5:
        findings.append(_finding("radius-scale", "P2", "design", "%d distinct radii; a scale of three or four is enough" % len(radii), "radius", value=len(radii)))
    seen = {}
    for name, value in colors.items():
        key = str(value).lower()
        if key in seen:
            findings.append(_finding("duplicate-colour", "P2", "design", "colors.%s repeats colors.%s (%s)" % (name, seen[key], value), "colors.%s" % name))
        else:
            seen[key] = name
    if source_text:
        for name in colors:
            if not re.search(r"(^|[^\w-])%s([^\w-]|$)" % re.escape(name), source_text, re.I):
                findings.append(_finding("orphan-token", "P2", "design", "colors.%s is declared and never used" % name, "colors.%s" % name))
    for role in ("surface", "text", "danger", "outline"):
        if role not in colors and ("on" + role[0].upper() + role[1:]) not in colors:
            findings.append(_finding("missing-role", "P1", "design", "no %s colour role" % role, "colors.%s" % role))
    for name in (tokens.get("type") or {}):
        if name not in ("display", "title", "body", "label"):
            findings.append(_finding("type-role", "P2", "design", "type.%s is outside the four roles the standards name" % name, "type.%s" % name))
    return findings


def grade_for(dimension, findings):
    own = [f for f in findings if f["dimension"] == dimension]
    penalty = sum(WEIGHT.get(f["severity"], 5) for f in own)
    score = max(0, 100 - penalty)
    grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"
    return {"dimension": dimension, "grade": grade, "score": score,
            "basis": "%d finding(s) in %s, weighted %d" % (len(own), dimension, penalty), "findings": len(own)}


def build_report(meta, findings, checks, skipped):
    grades = [grade_for(d, findings) for d in DIMENSIONS]
    judged = [f for f in findings if f["label"] == "judged"]
    return {
        "schema": SCHEMA,
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repro": meta,
        "checks": checks,
        "findings": findings,
        "findingsWithoutEvidence": len([f for f in findings if not f["evidence"]]),
        "grades": grades,
        "skipped": skipped,
        "estimated": bool(findings) and len(judged) / len(findings) > 0.5,
        "summary": "%d finding(s), %d measured check(s), %d skipped, grade %s" % (
            len(findings), len([c for c in checks if c["status"] == "measured"]), len(skipped),
            " ".join("%s %s" % (g["dimension"], g["grade"]) for g in grades)),
    }


def diff_reports(previous, current):
    if not previous:
        return None
    key = lambda f: "%s:%s" % (f["rule"], (f.get("evidence") or {}).get("where") or (f.get("evidence") or {}).get("file"))
    before = {key(f) for f in previous.get("findings", [])}
    after = {key(f) for f in current.get("findings", [])}
    return {"previous": previous.get("generatedAt"), "added": len(after - before),
            "fixed": len(before - after), "unchanged": len(after & before)}


def summary_lines(report, limit=20):
    lines = [report["summary"]]
    groups = {}
    for finding in report["findings"]:
        key = (finding["severity"], finding["rule"])
        group = groups.setdefault(key, {"count": 0, "first": finding})
        group["count"] += 1
    ordered = sorted(groups.items(), key=lambda item: (-WEIGHT.get(item[0][0], 5), -item[1]["count"]))
    room = max(1, limit - 1 - len(report["skipped"]))
    for (severity, rule), group in ordered[:room]:
        evidence = group["first"]["evidence"]
        where = "%s:%s" % (evidence["file"], evidence["line"]) if evidence.get("file") else evidence.get("where", "measured")
        times = " x%d" % group["count"] if group["count"] > 1 else ""
        lines.append("%s %s%s %s %s" % (severity, rule, times, where, group["first"]["message"]))
    if report["estimated"]:
        lines.append("the grade is an estimate: most findings are judged, not measured")
    for entry in report["skipped"]:
        lines.append("skipped %s: %s" % (entry["check"], entry["reason"]))
    return lines


def run(args):
    checks, skipped, findings = [], [], []
    files = walk(args.src) if os.path.isdir(args.src) else []
    findings.extend(scan_source(files))
    checks.append({"id": "source", "status": "measured", "reason": "%d Dart file(s) scanned" % len(files)})
    source_text = "\n".join(read(f) for f in files)

    if args.tokens and os.path.exists(args.tokens):
        tokens = json.loads(read(args.tokens))
        findings.extend(audit_tokens(tokens, source_text))
        checks.append({"id": "tokens", "status": "measured", "reason": "the token file was audited"})
    else:
        checks.append({"id": "tokens", "status": "skipped", "reason": "no token file given"})
        skipped.append({"check": "token file audit", "reason": "no token file given"})

    if args.goldens and os.path.isdir(args.goldens):
        shots = [f for f in os.listdir(args.goldens) if f.endswith(".png")]
        expected = args.cells
        checks.append({"id": "goldens", "status": "measured",
                       "reason": "%d of %d capture cells present" % (min(len(shots), expected), expected)})
        if len(shots) < expected:
            findings.append(_finding("missing-capture", "P1", "ux",
                                     "%d of the %d capture cells are missing; a missing cell is an open item"
                                     % (expected - len(shots), expected), "capture", value=expected - len(shots)))
    else:
        checks.append({"id": "goldens", "status": "skipped", "reason": "no golden directory given"})
        skipped.append({"check": "golden capture", "reason": "no golden directory given; the capture stage produces them"})

    meta = {"commit": args.commit or os.environ.get("GITHUB_SHA"), "src": args.src,
            "tokens": args.tokens, "goldens": args.goldens, "python": sys.version.split()[0]}
    report = build_report(meta, findings, checks, skipped)
    if args.prev and os.path.exists(args.prev):
        report["diff"] = diff_reports(json.loads(read(args.prev)), report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a Flutter screen's design from the source and the tokens.")
    parser.add_argument("--src", default="lib")
    parser.add_argument("--tokens")
    parser.add_argument("--goldens")
    parser.add_argument("--cells", type=int, default=12, help="capture cells expected in --goldens (3 sizes x 2 themes x 2 locales)")
    parser.add_argument("--out")
    parser.add_argument("--prev")
    parser.add_argument("--commit")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)

    report = run(args)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
    for line in summary_lines(report):
        print(line)
    if report.get("diff"):
        print("diff: %d new, %d fixed, %d unchanged" % (report["diff"]["added"], report["diff"]["fixed"], report["diff"]["unchanged"]))
    if args.strict and any(f["severity"] == "P0" for f in report["findings"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
