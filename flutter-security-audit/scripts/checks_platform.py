"""PL-01, PL-03: exported components, and the WebView that allows every host."""

import re

from catalog import make
from parsers import components
from textutil import redact

UNRESTRICTED_JS = re.compile(r"JavaScriptMode\.unrestricted|setJavaScriptMode\(\s*JavaScriptMode\.unrestricted")
NAVIGATE_ALL = re.compile(r"NavigationDecision\.navigate")
HOST_GUARD = re.compile(r"allowedHosts|allowed_hosts|Uri\.parse\([^)]*\)\.host|\.host\s*==|hostWhitelist|_allow")


def pl01(project):
    out = []
    for path in project.manifests():
        text = project.text(path)
        for component in components(text):
            if component["launcher"]:
                continue
            attrs = component["attrs"]
            tag = component["tag"]
            if attrs.get("permission"):
                continue
            value = attrs.get("exported")
            name = attrs.get("name", "(unnamed)")
            if value == "false":
                continue
            out.append(make(
                "PL-01",
                severity="High" if value == "true" else "Medium",
                confidence="verified" if value == "true" else "suspected",
                title="Exported %s: %s" % (tag, name),
                note=None if value == "true" else
                     "No exported attribute with an intent filter; the platform default made it exported before API 31.",
                evidence=[{"file": project.rel(path),
                           "line": _line_of(text, name),
                           "redacted": '<%s android:name="%s">' % (tag, name)}]))
    return out


def pl03(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not UNRESTRICTED_JS.search(text):
            continue
        if not NAVIGATE_ALL.search(text):
            out.append(make("PL-03", severity="Low", confidence="suspected", reach="unknown",
                            title="WebView with unrestricted JavaScript and no navigation decision in this file",
                            note="Confirm in the file that builds the controller whether a delegate exists elsewhere.",
                            evidence=[{"file": project.rel(path),
                                       "line": _line_of(text, "JavaScriptMode.unrestricted"),
                                       "redacted": "JavaScriptMode.unrestricted"}]))
            continue
        if HOST_GUARD.search(text):
            continue
        out.append(make("PL-03", severity="High", confidence="verified",
                        title="WebView allows script and every host",
                        evidence=[{"file": project.rel(path),
                                   "line": _line_of(text, "NavigationDecision.navigate"),
                                   "redacted": redact("NavigationDecision.navigate", "")}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return number
    return 1


RUNNERS = {"PL-01": pl01, "PL-03": pl03}
