"""CD-03 through osv-scanner: advisories for the versions the lockfile resolves."""

import json
import shutil
import subprocess

from catalog import blocked, make

MISSING = ("osv-scanner is not installed, so the resolved versions cannot be checked against advisories. "
           "Install it, or accept that this check did not run.")


def scan(project):
    if shutil.which("osv-scanner") is None:
        return [blocked("CD-03", MISSING)]
    lock = project.lock()
    if lock is None:
        return [blocked("CD-03", "no pubspec.lock, so the resolved versions are unknown")]
    try:
        done = subprocess.run(
            ["osv-scanner", "--lockfile=" + str(lock), "--format=json"],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as error:
        return [blocked("CD-03", "osv-scanner could not run: %s" % error)]
    if not done.stdout.strip():
        return [blocked("CD-03", "osv-scanner returned nothing: %s" % (done.stderr.strip()[:200] or "no output"))]
    try:
        data = json.loads(done.stdout)
    except ValueError:
        return [blocked("CD-03", "osv-scanner output was not JSON")]

    out = []
    for result in data.get("results", []):
        for package in result.get("packages", []):
            name = (package.get("package") or {}).get("name", "?")
            version = (package.get("package") or {}).get("version", "?")
            for advisory in package.get("vulnerabilities", []):
                out.append(make(
                    "CD-03", severity="High", confidence="verified",
                    title="%s %s has %s" % (name, version, advisory.get("id", "an advisory")),
                    impact=(advisory.get("summary") or "A published advisory matches this version.")[:300],
                    fix="Upgrade past the fixed version, or remove the package.",
                    evidence=[{"file": project.rel(lock), "line": _line_of(project, lock, name),
                               "redacted": "%s %s" % (name, version)}]))
    return out


def _line_of(project, path, needle):
    for number, line in enumerate(project.lines(path), 1):
        if needle in line:
            return number
    return 1
