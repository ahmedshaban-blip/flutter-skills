"""ST-01, ST-02, ST-06, ST-07: credentials, secret files, logs, backup."""

import re

from artifact import for_check
from catalog import make
from parsers import manifest_elements
from textutil import block, redact

KEY_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Critical"),
    ("live provider secret key", re.compile(r"\bsk_live_[0-9A-Za-z]{10,}"), "Critical"),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{20,}|\bgithub_pat_[0-9A-Za-z_]{20,}"), "Critical"),
    ("Slack token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}"), "Critical"),
    ("AWS access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "Critical"),
    ("JSON Web Token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), "High"),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"), "Medium"),
]

ASSIGNMENT = re.compile(
    r"(?i)\b(api[_-]?key|secret|token|password|passwd|client[_-]?secret|private[_-]?key)\b"
    r"\s*[:=]\s*(['\"])([^'\"]{8,})\2"
)
PLACEHOLDER = re.compile(
    r"(?i)(your|xxx|changeme|example|placeholder|todo|dart-define|fromenvironment|process\.env|<)"
)

SECRET_FILES = [
    ("key.properties", "Critical"),
    (".env", "High"),
    ("*.jks", "Critical"),
    (".keystore", "Critical"),
    ("*.p12", "Critical"),
    ("*.pem", "Critical"),
]

LOG_CALL = re.compile(r"\b(print|debugPrint|log|developer\.log|logger\.\w+)\s*\(")
SENSITIVE = re.compile(r"(?i)\b(token|secret|password|passwd|authorization|bearer|api[_-]?key|access[_-]?token|refresh[_-]?token)\b")
PII = re.compile(r"(?i)\b(email|phone|national[_-]?id|card[_-]?number)\b")


def st01(project):
    out = list(for_check(project, "ST-01"))
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            hit = False
            for name, pattern, severity in KEY_PATTERNS:
                match = pattern.search(line)
                if not match:
                    continue
                hit = True
                out.append(make(
                    "ST-01", severity=severity, confidence="verified",
                    title="Credential in Dart source: %s" % name,
                    evidence=[{"file": project.rel(path), "line": number,
                               "redacted": redact(line, match.group(0))}]))
            if hit:
                continue
            match = ASSIGNMENT.search(line)
            if not match or PLACEHOLDER.search(match.group(3)):
                continue
            out.append(make(
                "ST-01", severity="Medium", confidence="suspected", reach="unknown",
                title="Assigned value looks like a credential: %s" % match.group(1),
                note="Read the line. A service credential is Critical; a publishable identifier is Info.",
                evidence=[{"file": project.rel(path), "line": number,
                           "redacted": redact(line, match.group(3))}]))
    return out


def st02(project):
    import fnmatch
    out = list(for_check(project, "ST-02"))
    for path in project.files():
        for pattern, severity in SECRET_FILES:
            if not fnmatch.fnmatch(path.name, pattern):
                continue
            ignored = project.ignored(path)
            out.append(make(
                "ST-02",
                severity="Info" if ignored else severity,
                confidence="verified",
                reach="release",
                title="Secret file in the tree: %s" % path.name,
                note="Present and gitignored; confirm it is not in the git history." if ignored else
                     "Present and not gitignored, so it is tracked or would be committed.",
                evidence=[{"file": project.rel(path), "line": 1, "redacted": project.rel(path)}]))
    return out


def st06(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        lines = text.splitlines()
        guarded = "kDebugMode" in text
        for number, line in enumerate(lines, 1):
            match = LOG_CALL.search(line)
            if not match:
                continue
            scope = block(text, number)
            if SENSITIVE.search(scope):
                severity = "High"
            elif PII.search(scope):
                severity = "Medium"
            else:
                continue
            local_guard = "kDebugMode" in "".join(lines[max(number - 4, 0):number + 1])
            out.append(make(
                "ST-06", severity=severity,
                confidence="verified" if SENSITIVE.search(line) else "suspected",
                reach="debug-only" if (guarded and local_guard) else "release",
                title="Sensitive value passed to %s" % match.group(1),
                evidence=[{"file": project.rel(path), "line": number, "redacted": line.strip()}]))
    return out


def st07(project):
    out = []
    for path in project.manifests():
        text = project.text(path)
        for tag, attrs in manifest_elements(text):
            if tag != "application":
                continue
            value = attrs.get("allowBackup")
            rules = "dataExtractionRules" in attrs or "fullBackupContent" in attrs
            if value == "false":
                continue
            out.append(make(
                "ST-07",
                severity="Medium",
                confidence="verified" if value == "true" else "suspected",
                title="Backup enabled for app data" if value == "true" else "Backup left at the platform default",
                note=None if rules else "No data extraction rules exclude the sensitive files.",
                evidence=[{"file": project.rel(path), "line": _line_of(text, "allowBackup"),
                           "redacted": 'android:allowBackup="%s"' % (value or "default")}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return number
    return 1


RUNNERS = {"ST-01": st01, "ST-02": st02, "ST-06": st06, "ST-07": st07}
