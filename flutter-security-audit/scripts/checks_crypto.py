"""CR-01 to CR-05: the cipher, the hash, the random, and the key."""

import re

from catalog import make

ECB = re.compile(r"AESMode\.ecb|mode:\s*AESMode\.ecb")
FIXED_IV = re.compile(r"IV\.fromUtf8\(\s*['\"]|IV\.fromLength\(\s*\d+\s*\)|iv:\s*['\"][^'\"]{4,}['\"]")
LITERAL_KEY = re.compile(r"(?:Key|HiveAesCipher)\.fromUtf8\(\s*['\"][^'\"]{8,}['\"]|key:\s*['\"][^'\"]{8,}['\"]")
FAST_HASH = re.compile(r"\b(md5|sha1)\.convert\(|\bsha256\.convert\(")
PASSWORD = re.compile(r"(?i)pass(word|wd)?\b")
WEAK_RANDOM = re.compile(r"(?<![.])Random\(\s*\)")
SECURITY_VALUE = re.compile(r"(?i)(token|otp|nonce|reset|code|session|state|salt|key|secret)")
KEY_FROM_STORAGE = re.compile(r"(?i)(rootBundle\.load\([^)]*key|File\([^)]*\.key|getString\([^)]*key)")
ROTATION = re.compile(r"(?i)(deleteKey|deleteAll|rotate|invalidate|resetKeys)")
KEY_USE = re.compile(r"(?i)(flutter_secure_storage|Key\.fromUtf8|HiveAesCipher|encrypt\()")


def cr01(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            for pattern, title, severity in (
                (ECB, "ECB mode used", "High"),
                (FIXED_IV, "Fixed or zero IV", "High"),
                (LITERAL_KEY, "Key literal in the code", "Critical"),
            ):
                if not pattern.search(line):
                    continue
                out.append(make("CR-01", severity=severity, confidence="verified",
                                title=title,
                                evidence=[{"file": project.rel(path), "line": number,
                                           "redacted": _redact_line(line)}]))
    return out


def cr02(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        for number, line in enumerate(text.splitlines(), 1):
            if not FAST_HASH.search(line):
                continue
            scope = "\n".join(text.splitlines()[max(number - 3, 0):number + 2])
            if not PASSWORD.search(scope):
                continue
            out.append(make("CR-02", severity="High", confidence="verified",
                            title="Password hashed with a fast hash",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cr03(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        for number, line in enumerate(text.splitlines(), 1):
            if not WEAK_RANDOM.search(line) or "Random.secure" in line:
                continue
            scope = "\n".join(text.splitlines()[max(number - 3, 0):number + 2])
            if not SECURITY_VALUE.search(scope):
                continue
            out.append(make("CR-03", severity="High", confidence="verified",
                            title="Random() used where the value must be unguessable",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cr04(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not KEY_FROM_STORAGE.search(line):
                continue
            out.append(make("CR-04", severity="High", confidence="verified",
                            title="Key material read from storage the app can read",
                            note="The keystore is the only place a key is out of reach of the app's own files.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def cr05(project):
    uses = []
    for path in project.dart():
        text = project.text(path)
        if not KEY_USE.search(text) or ROTATION.search(text):
            continue
        uses.append((path, text))
    out = []
    for path, text in uses[:1]:
        out.append(make("CR-05", severity="Medium", confidence="suspected",
                        title="Key used with no rotation or invalidation path",
                        note="Read the storage layer: confirm no deleteKey on enrollment change and no rotation.",
                        evidence=[{"file": project.rel(path), "line": _line_of(text, "secure"),
                                   "redacted": "no deleteKey, rotate or invalidate call in the project"}]))
    return out


def _redact_line(line):
    return re.sub(r"(['\"])[^'\"]{8,}(['\"])", r"\1***\2", line.strip())


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line.lower():
            return number
    return 1


RUNNERS = {"CR-01": cr01, "CR-02": cr02, "CR-03": cr03, "CR-04": cr04, "CR-05": cr05}
