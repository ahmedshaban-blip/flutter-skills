"""CD-02, CD-04 to CD-07: updates, dependencies, and where untrusted data goes."""

import re

from catalog import make

UPDATE_GATE = re.compile(r"(?i)(minimumVersion|minVersion|forceUpdate|UpdateGate|appStoreVersion|"
                         r"update_required|versionCheck)")
GIT_DEP = re.compile(r"^\s{2,}git:\s*$")
GIT_URL = re.compile(r"^\s+url:\s*(\S+)")
GIT_REF = re.compile(r"^\s+ref:\s*(\S+)", re.M)
PATH_DEP = re.compile(r"^\s{2,}path:\s*(\S+)")
HTML_SINK = re.compile(r"(?:loadHtmlString|loadRequest)\s*\(\s*(?!['\"])")
SQL_CONCAT = re.compile(r"(?i)(rawQuery|rawInsert|rawUpdate|execute)\s*\(\s*['\"][^'\"]*['\"]\s*\+")
DYNAMIC_LOAD = re.compile(r"(Isolate\.spawnUri\s*\(|import\s+'dart:mirrors'|Function\.apply\s*\()")
REMOTE_VALUE = re.compile(r"json\s*\[\s*['\"](url|redirect|route|next|deeplink)['\"]\s*\]")


def cd02(project):
    for path in project.dart():
        if UPDATE_GATE.search(project.text(path)):
            return []
    for path in project.dart():
        if path.name in ("main.dart",):
            return [make("CD-02", severity="Medium", confidence="suspected",
                         title="No update gate anywhere in the project",
                         note="Confirm the app has no minimum-version check; without one a security fix cannot reach a user.",
                         evidence=[{"file": project.rel(path), "line": 1,
                                    "redacted": "no minimumVersion, forceUpdate or UpdateGate in the project"}])]
    return []


def cd04(project):
    out = []
    pubspec = project.pubspec()
    if pubspec is None:
        return out
    lines = project.lines(pubspec)
    for number, line in enumerate(lines, 1):
        if GIT_DEP.match(line):
            block = "\n".join(lines[number:number + 5])
            if GIT_REF.search(block):
                continue
            out.append(make("CD-04", severity="Medium", confidence="verified",
                            title="Git dependency with no ref",
                            note="A branch head moves; the shipped code can change without a review.",
                            evidence=[{"file": project.rel(pubspec), "line": number,
                                       "redacted": line.strip()}]))
        match = PATH_DEP.match(line)
        if match:
            out.append(make("CD-04", severity="Low", confidence="verified",
                            title="Path dependency: %s" % match.group(1),
                            evidence=[{"file": project.rel(pubspec), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cd05(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not (HTML_SINK.search(line) or SQL_CONCAT.search(line)):
                continue
            out.append(make("CD-05", severity="High", confidence="suspected",
                            title="Untrusted value reaching a rendering or query sink",
                            note="Confirm where the value comes from: a link, a response or a parameter is untrusted.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cd06(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not DYNAMIC_LOAD.search(line):
                continue
            out.append(make("CD-06", severity="High", confidence="verified",
                            title="Code loaded from outside the app bundle",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cd07(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not REMOTE_VALUE.search(line):
                continue
            out.append(make("CD-07", severity="Medium", confidence="suspected",
                            title="Server field used as a destination",
                            note="Confirm the field is validated against a fixed list before use.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


RUNNERS = {"CD-02": cd02, "CD-04": cd04, "CD-05": cd05, "CD-06": cd06, "CD-07": cd07}
