"""Assemble the report: checks, verdict, JSON, and the readable layer."""

import subprocess
from datetime import datetime, timezone

import catalog
import tools as tooling

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}

NOT_DONE = ["dynamic analysis", "runtime instrumentation", "traffic interception",
            "penetration testing", "backend review", "runtime proof of reachability"]


def git_state(root):
    def run(args):
        try:
            done = subprocess.run(["git", "-C", str(root)] + args,
                                  capture_output=True, text=True, timeout=10)
            return done.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    return {
        "commit": run(["rev-parse", "--short", "HEAD"]) or None,
        "branch": run(["rev-parse", "--abbrev-ref", "HEAD"]) or None,
        "dirty": bool(run(["status", "--porcelain"])),
    }


def verdict(summary):
    if summary["critical"] or summary["high"]:
        return "FAIL"
    if summary["blocked"]:
        return "BLOCKED"
    if summary["medium"] or summary["low"] or summary["info"]:
        return "PASS WITH NON-BLOCKING ISSUES"
    return "PASS"


def nothing_could_run(rep):
    """True when every check in scope is blocked or skipped: no report to give."""
    in_scope = [c for c in rep["checks"] if c["status"] != "skipped"]
    return bool(in_scope) and all(c["status"] == "blocked" for c in in_scope)


def build(project, results, profiles, tools_state):
    findings = []
    checks = []
    missing = tooling.missing_by_check(tools_state)
    for check_id in catalog.CHECKS:
        if not catalog.in_profiles(check_id, profiles):
            checks.append({"id": check_id, "status": "skipped",
                           "reason": "profile %s is not in this run" % catalog.entry(check_id)["profile"]})
            continue
        items = results.get(check_id, [])
        blocked_items = [item for item in items if item.get("blocked")]
        skipped_items = [item for item in items if item.get("skipped")]
        found = [item for item in items if not item.get("blocked") and not item.get("skipped")]
        if blocked_items:
            checks.append({"id": check_id, "status": "blocked", "reason": blocked_items[0]["reason"]})
        elif skipped_items:
            checks.append({"id": check_id, "status": "skipped", "reason": skipped_items[0]["reason"]})
        elif found:
            row = {"id": check_id, "status": "finding",
                   "reason": "%d finding%s" % (len(found), "" if len(found) == 1 else "s")}
            if missing.get(check_id):
                row["second_opinion_missing"] = list(missing[check_id])
            checks.append(row)
        elif missing.get(check_id):
            absent = missing[check_id]
            checks.append({"id": check_id, "status": "blocked",
                           "reason": "%s %s not installed, so %s ran without %s"
                                     % (", ".join(absent), "is" if len(absent) == 1 else "are",
                                        check_id, "it" if len(absent) == 1 else "them")})
        else:
            checks.append({"id": check_id, "status": "pass", "reason": None})
        findings.extend(found)

    findings.sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9), f["check"],
                                 f["evidence"][0]["file"] if f["evidence"] else ""))
    for number, finding in enumerate(findings, 1):
        finding["id"] = "F-%03d" % number

    summary = dict((key, 0) for key in ("critical", "high", "medium", "low", "info"))
    for finding in findings:
        summary[finding["severity"].lower()] += 1
    summary["blocked"] = len([c for c in checks if c["status"] == "blocked"])
    summary["skipped"] = len([c for c in checks if c["status"] == "skipped"])

    return {
        "schema": "flutter-security-audit/1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "standard": {"masvs": catalog.MASVS_VERSION, "profiles": profiles},
        "project": dict(git_state(project.root), root="."),
        "tools": tools_state,
        "coverage": {
            "checks_run": len([c for c in checks if c["status"] not in ("skipped",)]),
            "checks_total": len(catalog.CHECKS),
            "catalogue": "full",
            "groups": list(catalog.GROUPS),
        },
        "verdict": verdict(summary),
        "summary": summary,
        "checks": checks,
        "findings": findings,
        "not_done": list(NOT_DONE),
    }


def markdown(rep):
    s = rep["summary"]
    lines = [
        "# SecurityAudit report",
        "",
        "**%s** - %d critical, %d high, %d medium, %d low, %d info, %d blocked." % (
            rep["verdict"], s["critical"], s["high"], s["medium"], s["low"], s["info"], s["blocked"]),
        "",
        "- Project: `%s` at `%s`%s" % (rep["project"].get("branch"), rep["project"].get("commit"),
                                       ", working tree dirty" if rep["project"].get("dirty") else ""),
        "- Standard: MASVS %s, profiles %s" % (rep["standard"]["masvs"], ", ".join(rep["standard"]["profiles"])),
        "- Tools: %s" % (", ".join("%s %s" % (k, v) for k, v in sorted(rep["tools"].items())) or "bundled scanner only"),
        "- Coverage: %d of %d checks ran across the %d MASVS groups. %d skipped, %d blocked. "
        "A skipped check is one that needs an input you did not give; a blocked check is one that could not run at all." % (
            rep["coverage"]["checks_run"], rep["coverage"]["checks_total"],
            len(rep["coverage"]["groups"]), s["skipped"], s["blocked"]),
        "",
        "## The few things that matter",
        "",
    ]
    for finding in rep["findings"][:7]:
        where = finding["evidence"][0] if finding["evidence"] else {"file": "?", "line": 0}
        lines.extend([
            "### %s. %s" % (finding["id"], finding["title"]),
            "- **%s**%s at `%s:%s`" % (finding["severity"],
                                       "" if finding["confidence"] == "verified" else " (suspected)",
                                       where["file"], where["line"]),
            "- Impact: %s" % finding["impact"],
            "- Fix: %s" % finding["fix"],
            "- `%s` / `%s` / `%s` / `%s`" % (finding["control"], finding["maswe"],
                                             finding["top10"], finding["profile"]),
            "",
        ])
    if not rep["findings"]:
        lines.extend(["No finding at any severity.", ""])

    lines.extend(["## Coverage", "", "| Check | Status | Note |", "| --- | --- | --- |"])
    for check in rep["checks"]:
        lines.append("| %s | %s | %s |" % (check["id"], check["status"], check["reason"] or ""))
    lines.extend(["", "## Appendix", "", "### All findings", "",
                  "| # | Severity | Check | Where | Control | Weakness | Top 10 |",
                  "| --- | --- | --- | --- | --- | --- | --- |"])
    for finding in rep["findings"]:
        where = finding["evidence"][0] if finding["evidence"] else {"file": "?", "line": 0}
        lines.append("| %s | %s | %s | `%s:%s` | %s | %s | %s |" % (
            finding["id"], finding["severity"], finding["check"], where["file"], where["line"],
            finding["control"], finding["maswe"], finding["top10"]))
    lines.extend(["", "### Not done", ""] + ["- %s" % item for item in rep["not_done"]])
    lines.extend(["", "### Coverage of the standard", ""])
    for group in rep["coverage"]["groups"]:
        rows = [c for c in rep["checks"] if catalog.group_of(c["id"]) == group]
        counted = dict((status, len([c for c in rows if c["status"] == status]))
                       for status in ("pass", "finding", "blocked", "skipped"))
        lines.append("- %s: %d checks, %d pass, %d finding, %d blocked, %d skipped" % (
            group, len(rows), counted["pass"], counted["finding"], counted["blocked"], counted["skipped"]))
    lines.extend(["", "Passing these checks means these checks passed. It does not mean the app is secure.", ""])
    return "\n".join(lines)
