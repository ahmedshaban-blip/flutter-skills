"""NW-01, NW-02, NW-03: cleartext, certificate validation, plain HTTP."""

import re

from catalog import make
from parsers import dig, manifest_elements, plist
from textutil import block, redact

CLEARTEXT_ATTR = re.compile(r'cleartextTrafficPermitted\s*=\s*"true"', re.I)
HTTP_URL = re.compile(r"http://([A-Za-z0-9._:\[\]-]+)")
BAD_CERT = re.compile(r"(?:badCertificateCallback\s*[:=]|onBadCertificate\s*:)")
OVERRIDES = re.compile(r"HttpOverrides\.global\s*=")
ACCEPTS = re.compile(r"(?:=>\s*true|return\s+true)")

ALLOWED_HOSTS = (
    "localhost", "127.0.0.1", "0.0.0.0", "10.0.2.2", "::1",
    "www.w3.org", "schemas.android.com", "schemas.xmlsoap.org", "xmlpull",
)


def nw01(project):
    out = []
    for path in project.manifests():
        text = project.text(path)
        for tag, attrs in manifest_elements(text):
            if tag != "application" or attrs.get("usesCleartextTraffic") != "true":
                continue
            out.append(make("NW-01", severity="High", confidence="verified",
                            title="usesCleartextTraffic is true",
                            evidence=[{"file": project.rel(path),
                                       "line": _line_of(text, "usesCleartextTraffic"),
                                       "redacted": 'android:usesCleartextTraffic="true"'}]))
    for path in project.network_configs():
        text = project.text(path)
        lines = text.splitlines()
        for number, line in enumerate(lines, 1):
            if not CLEARTEXT_ATTR.search(line):
                continue
            base = "<base-config" in "\n".join(lines[:number - 1])
            out.append(make("NW-01", severity="High" if base else "Medium", confidence="verified",
                            title="Network security config permits cleartext",
                            note=None if base else "Scoped to a domain config; read which domain.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    for path in project.plists():
        data = plist(path.read_bytes()) if path.exists() else {}
        ats = dig(data, "NSAppTransportSecurity")
        if not isinstance(ats, dict):
            continue
        if ats.get("NSAllowsArbitraryLoads") is True:
            out.append(make("NW-01", severity="High", confidence="verified",
                            title="App Transport Security disabled",
                            evidence=[{"file": project.rel(path),
                                       "line": _line_of(project.text(path), "NSAllowsArbitraryLoads"),
                                       "redacted": "NSAllowsArbitraryLoads = true"}]))
        if ats.get("NSExceptionAllowsInsecureHTTPLoads") is True:
            out.append(make("NW-01", severity="Medium", confidence="verified",
                            title="Insecure HTTP exception in App Transport Security",
                            evidence=[{"file": project.rel(path),
                                       "line": _line_of(project.text(path), "NSExceptionAllowsInsecureHTTPLoads"),
                                       "redacted": "NSExceptionAllowsInsecureHTTPLoads = true"}]))
    return out


def nw02(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        for number, line in enumerate(text.splitlines(), 1):
            if OVERRIDES.search(line):
                out.append(make("NW-02", severity="Critical", confidence="verified",
                                title="HttpOverrides installed globally",
                                note="Read the override class: accepting every certificate removes TLS guarantees.",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
                continue
            if not BAD_CERT.search(line):
                continue
            scope = block(text, number, after=4)
            if not ACCEPTS.search(scope):
                continue
            out.append(make("NW-02", severity="Critical", confidence="verified",
                            title="Certificate validation callback accepts any certificate",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": redact(line, "")}]))
    return out


def nw03(project):
    out = []
    targets = list(project.dart()) + [p for p in project.with_suffix(".json", ".yaml", ".yml", ".properties")]
    for path in targets:
        for number, line in enumerate(project.lines(path), 1):
            if "xmlns" in line or line.strip().startswith(("//", "*")):
                continue
            match = HTTP_URL.search(line)
            if not match:
                continue
            host = match.group(1)
            if any(host.startswith(allowed) for allowed in ALLOWED_HOSTS):
                continue
            out.append(make("NW-03", severity="High", confidence="verified",
                            title="Plain HTTP endpoint: %s" % host,
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": redact(line, match.group(0))}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return number
    return 1


RUNNERS = {"NW-01": nw01, "NW-02": nw02, "NW-03": nw03}
