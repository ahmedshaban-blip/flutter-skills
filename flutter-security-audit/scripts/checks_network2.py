"""NW-04, NW-05: a pin that is only a claim, and a backend message shown to a user."""

import re

from catalog import make

PIN_CLAIM = re.compile(r"(?i)(certificate pinning|public key pinning|pinned certificate)")
PIN_CODE = re.compile(r"(?i)(sha256/|pinnedCertificate|SecurityContext|setTrustedCertificates|"
                      r"X509|badCertificateCallback\s*[:=]\s*\([^)]*\)\s*(?:async\s*)?\{|"
                      r"checkServerTrusted)")
BACKEND_TEXT = re.compile(r"(?i)Text\(\s*(?:[A-Za-z_][\w.]*\.)?(?:toString\(\)|body|message|error)")
ERROR_VALUE = re.compile(r"(?i)(e|error|exception|err)\.toString\(\)|Text\(\s*['\"]\$")


def nw04(project):
    claimed = []
    for path in project.dart():
        text = project.text(path)
        if not PIN_CLAIM.search(text):
            continue
        claimed.append(path)
    if not claimed:
        return []
    for path in project.dart():
        if PIN_CODE.search(project.text(path)):
            return []
    path = claimed[0]
    return [make("NW-04", severity="Medium", confidence="suspected",
                 title="Pinning described in the code but no pin found",
                 note="Search the project for a pin: none of the pinning APIs appear.",
                 evidence=[{"file": project.rel(path), "line": _line_of(project.text(path), "pinning"),
                            "redacted": "claim without a pin"}])]


def nw05(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not (BACKEND_TEXT.search(line) or ERROR_VALUE.search(line)):
                continue
            if "Text(" not in line:
                continue
            out.append(make("NW-05", severity="Low", confidence="suspected",
                            title="Backend or exception text rendered to the user",
                            note="Confirm the value comes from a response or an exception, not a fixed string.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line.lower():
            return number
    return 1


RUNNERS = {"NW-04": nw04, "NW-05": nw05}
