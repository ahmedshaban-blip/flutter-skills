"""SecurityAudit scanner. Standard library only, Python 3.9 and newer.

    python3 scripts/scan.py tools --root .
    python3 scripts/scan.py run --root . --out .security/security-report.json

Exit codes: 0 nothing at the threshold, 1 threshold met, 2 the audit could not
run, 3 bad arguments.
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import catalog  # noqa: E402
import report as reporting  # noqa: E402
import runners  # noqa: E402
import tools as tooling  # noqa: E402
from project import Project  # noqa: E402

RUNNERS = runners.RUNNERS


def looks_like_flutter(project):
    if project.pubspec() is not None:
        return True
    if (project.root / "lib").is_dir():
        return True
    return any(True for _ in project.manifests())


def exit_code(rep, fail_on):
    if fail_on == "none":
        return 0
    if fail_on == "any" and (rep["findings"] or rep["summary"]["blocked"]):
        return 1
    if fail_on == "high" and (rep["summary"]["critical"] or rep["summary"]["high"]):
        return 1
    if fail_on == "critical" and rep["summary"]["critical"]:
        return 1
    return 0

def cmd_tools(args):
    print(json.dumps(tooling.report(Project(args.root).root), indent=2))
    return 0


def cmd_run(args):
    try:
        project = Project(args.root)
    except ValueError as error:
        print("SecurityAudit: %s" % error, file=sys.stderr)
        return 2
    if not looks_like_flutter(project):
        print("SecurityAudit: no pubspec.yaml, lib/ or AndroidManifest.xml under %s" % args.root, file=sys.stderr)
        return 2

    profiles = [p.strip() for p in args.profiles.split(",") if p.strip()]
    project.store_listing = args.store_listing
    project.artifact = args.artifact
    unknown = [p for p in profiles if p not in catalog.PROFILES]
    if unknown:
        print("SecurityAudit: unknown profile(s): %s" % ", ".join(unknown), file=sys.stderr)
        return 3

    results = runners.run_all(project, profiles)
    rep = reporting.build(project, results, profiles, tooling.detect())
    if reporting.nothing_could_run(rep):
        absent = [name for name, state in rep["tools"].items() if state != "present"]
        print("SecurityAudit: nothing in scope could run, so there is no report to give. "
              "Missing: %s. Install what you can, or pass the inputs the checks need."
              % (", ".join(absent) or "no tool, and no input"), file=sys.stderr)
        return 2
    out = Path(args.out)
    if not out.is_absolute():
        out = project.root / out
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rep, indent=2) if args.pretty else json.dumps(rep, separators=(",", ":"))
    if args.format in ("json", "both"):
        out.write_text(text + "\n", encoding="utf-8")
    if args.format in ("md", "both"):
        out.with_suffix(".md").write_text(reporting.markdown(rep), encoding="utf-8")

    summary = rep["summary"]
    print("%s: %d critical, %d high, %d medium, %d low, %d info, %d blocked. %d of %d checks run." % (
        rep["verdict"], summary["critical"], summary["high"], summary["medium"],
        summary["low"], summary["info"], summary["blocked"],
        rep["coverage"]["checks_run"], rep["coverage"]["checks_total"]))
    for finding in rep["findings"][:10]:
        where = finding["evidence"][0] if finding["evidence"] else {"file": "?", "line": 0}
        print("  %s %s %s %s:%s" % (finding["id"], finding["severity"], finding["check"],
                                    where["file"], where["line"]))
    print("report: %s" % out)
    return exit_code(rep, args.fail_on)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="scan.py", description="Flutter security audit, read-only.")
    sub = parser.add_subparsers(dest="command")

    tools_cmd = sub.add_parser("tools", help="detect installed tools and print install commands")
    tools_cmd.add_argument("--root", default=".")
    tools_cmd.set_defaults(func=cmd_tools)

    run_cmd = sub.add_parser("run", help="run the audit")
    run_cmd.add_argument("--root", default=".")
    run_cmd.add_argument("--out", default=".security/security-report.json")
    run_cmd.add_argument("--format", choices=["json", "md", "both"], default="both")
    run_cmd.add_argument("--profiles", default=",".join(catalog.PROFILES))
    run_cmd.add_argument("--fail-on", choices=["critical", "high", "any", "none"], default="critical")
    run_cmd.add_argument("--store-listing", default=None,
                         help="path or URL of the store listing, for the declaration check")
    run_cmd.add_argument("--artifact", default=None,
                         help="path to a built APK or IPA, for the artifact checks")
    run_cmd.add_argument("--pretty", action="store_true",
                         help="indent the JSON for a human; the default is compact to keep the read small")
    run_cmd.set_defaults(func=cmd_run)

    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 3
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
