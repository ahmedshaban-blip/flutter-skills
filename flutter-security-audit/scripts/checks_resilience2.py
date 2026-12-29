"""RS-03 to RS-05: how the release is signed, and what it checks about itself."""

import re

from catalog import make

DEBUG_SIGNING = re.compile(r"signingConfig\s+signingConfigs\.debug|signingConfig\s*=\s*signingConfigs\.debug")
KEYSTORE_REF = re.compile(r"storeFile\s+file\(\s*['\"]([^'\"]+)['\"]")
ROOT_SIGNAL = re.compile(r"(?i)(rootbeer|jailbreak|isRooted|rooted|frida|magisk)")
INTEGRITY = re.compile(r"(?i)(PlayIntegrity|SafetyNet|AppAttest|DeviceCheck|attestation|integrity)")


def rs03(project):
    out = []
    for path in project.gradles():
        for number, line in enumerate(project.lines(path), 1):
            if DEBUG_SIGNING.search(line):
                out.append(make("RS-03", severity="Critical", confidence="verified",
                                title="Release signed with the debug key",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
            match = KEYSTORE_REF.search(line)
            if not match:
                continue
            name = match.group(1).split("/")[-1]
            if any(found.name == name for found in project.files()):
                out.append(make("RS-03", severity="Critical", confidence="verified",
                                title="Signing keystore committed to the repository: %s" % name,
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
    return out


def rs04(project):
    for path in project.dart() + project.with_suffix(".kt", ".java", ".swift"):
        if ROOT_SIGNAL.search(project.text(path)):
            return []
    return [_absence("RS-04", "No root or jailbreak signal in the project",
                     "Add one only if the threat model needs it; decide what the app does when it fires.")]


def rs05(project):
    for path in project.dart() + project.with_suffix(".kt", ".java", ".swift"):
        if INTEGRITY.search(project.text(path)):
            return []
    return [_absence("RS-05", "No app integrity or attestation check in the project",
                     "Add Play Integrity or App Attest on the server side of the decision.")]


def _absence(check_id, title, note):
    return make(check_id, severity="Low", confidence="suspected", reach="unknown", title=title,
                note=note, evidence=[{"file": ".", "line": 0, "redacted": "no signal found in the project"}])


RUNNERS = {"RS-03": rs03, "RS-04": rs04, "RS-05": rs05}
