"""ST-03, ST-04, ST-05, ST-08: where the app puts a credential or personal data."""

import re

from catalog import make

PREFS_WRITE = re.compile(
    r"\.set(?:String|Int|Bool|Double|StringList)\(\s*['\"]([^'\"]+)['\"]"
)
SENSITIVE_KEY = re.compile(
    r"(?i)(token|secret|password|passwd|auth|session|email|phone|card|national|address|iban)"
)
FILE_WRITE = re.compile(r"writeAsString(?:Sync)?\(")
SENSITIVE_VALUE = re.compile(r"(?i)\b(token|secret|password|refreshToken|accessToken|apiKey)\b")

SECURE_STORAGE = re.compile(r"IOSOptions\(|AndroidOptions\(")
WEAK_ACCESSIBILITY = re.compile(r"accessibility:\s*KeychainAccessibility\.(first_unlock|passcode)\b")
RESET_ON_ERROR = re.compile(r"resetOnError:\s*true")
PLAIN_ANDROID = re.compile(r"encryptedSharedPreferences:\s*false")

DATABASE = re.compile(r"\b(openDatabase|Hive\.openBox|Isar\.open|openDatabaseSync)\s*\(")
ENCRYPTED = re.compile(r"(?i)(sqlcipher|encrypted|EncryptedDatabase|password:\s*['\"])")
PERSONAL_TABLE = re.compile(r"(?i)(user|account|profile|message|order|payment|address|contact)")

AUTH_HEADER = re.compile(r"(?i)['\"]authorization['\"]\s*:")
CACHE_WRITE = re.compile(r"(getTemporaryDirectory|getApplicationDocumentsDirectory|writeAsString|cache\.put)")


def st03(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            match = PREFS_WRITE.search(line)
            if match and SENSITIVE_KEY.search(match.group(1)):
                out.append(make("ST-03", severity="High", confidence="verified",
                                title="Sensitive value written to preferences: %s" % match.group(1),
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
                continue
            if FILE_WRITE.search(line) and SENSITIVE_VALUE.search(line):
                out.append(make("ST-03", severity="High", confidence="suspected",
                                title="Credential written to a plain file",
                                note="Read the block: confirm the value is a credential and the file is not encrypted.",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
    return out


def st04(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        for number, line in enumerate(text.splitlines(), 1):
            if WEAK_ACCESSIBILITY.search(line):
                out.append(make("ST-04", severity="Medium", confidence="verified",
                                title="Keychain accessibility weaker than the data needs",
                                note="first_unlock and passcode keep the item reachable while the device is locked.",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
            if RESET_ON_ERROR.search(line):
                out.append(make("ST-04", severity="Medium", confidence="verified",
                                title="Secure storage resets the item on read error",
                                note="The app continues with no credential instead of failing closed.",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
            if PLAIN_ANDROID.search(line):
                out.append(make("ST-04", severity="High", confidence="verified",
                                title="Android secure storage without encrypted preferences",
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": line.strip()}]))
    return out


def st05(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not DATABASE.search(text) or ENCRYPTED.search(text):
            continue
        if not PERSONAL_TABLE.search(text):
            continue
        number = _line_of(text, "open")
        out.append(make("ST-05", severity="High", confidence="suspected",
                        title="Unencrypted local store that looks like it holds personal data",
                        note="Read the schema: confirm a personal-data column and that no encryption wraps the store.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
    return out


def st08(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not AUTH_HEADER.search(text) or not CACHE_WRITE.search(text):
            continue
        number = _line_of(text, "authorization")
        out.append(make("ST-08", severity="High", confidence="suspected",
                        title="Authorization header near a cache write",
                        note="Read the block: confirm the header is written to disk with the response.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
    return out


def _at(text, number):
    lines = text.splitlines()
    if 1 <= number <= len(lines):
        return lines[number - 1].strip()
    return ""


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle.lower() in line.lower():
            return number
    return 1


RUNNERS = {"ST-03": st03, "ST-04": st04, "ST-05": st05, "ST-08": st08}
