"""Secrets inside a built APK or IPA, read with the standard library.

The artifact is a zip. Reading it needs no tool and no network, so this runs
wherever a build exists. It reads file names and strings; it never executes
anything, and it never stores a value it finds.
"""

import fnmatch
import re
import zipfile

from catalog import blocked, make

STRINGS = [
    ("private key", re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Critical"),
    ("live provider secret key", re.compile(rb"sk_live_[0-9A-Za-z]{10,}"), "Critical"),
    ("AWS access key id", re.compile(rb"AKIA[0-9A-Z]{16}"), "Critical"),
    ("Google API key", re.compile(rb"AIza[0-9A-Za-z_-]{35}"), "Medium"),
]

BUNDLED = [
    ("key.properties", "Critical"),
    ("*.jks", "Critical"),
    ("*.p12", "Critical"),
    ("*.pem", "Critical"),
    ("google-services.json", "Info"),
]

SCAN_SUFFIX = (".dex", ".json", ".xml", ".plist", ".txt", ".properties", ".yaml", ".yml")
MAX_MEMBER = 40 * 1024 * 1024


def scan(project):
    """Findings from the artifact named by --artifact, or None when there is none."""
    path = getattr(project, "artifact", None)
    if not path:
        return None
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as error:
        return [blocked("ST-01", "the artifact could not be opened: %s" % error)]

    out = []
    with archive:
        for info in archive.infolist():
            name = info.filename
            base = name.split("/")[-1]
            for pattern, severity in BUNDLED:
                if not fnmatch.fnmatch(base, pattern):
                    continue
                out.append(make("ST-02", severity=severity, confidence="verified",
                                title="Secret-shaped file inside the artifact: %s" % base,
                                evidence=[{"file": str(path), "line": 0, "redacted": name}]))
            if info.file_size > MAX_MEMBER or not name.endswith(SCAN_SUFFIX):
                continue
            try:
                data = archive.read(info)
            except (OSError, RuntimeError):
                continue
            for label, pattern, severity in STRINGS:
                if not pattern.search(data):
                    continue
                out.append(make("ST-01", severity=severity, confidence="verified",
                                title="Credential string inside the artifact: %s" % label,
                                note="Found in %s. The value is not stored." % name,
                                evidence=[{"file": str(path), "line": 0,
                                           "redacted": "%s in %s" % (label, name)}]))
    return out


def for_check(project, check_id):
    """Only the findings an artifact scan produced for one check."""
    found = scan(project)
    if found is None:
        return []
    return [item for item in found if item.get("blocked") or item["check"] == check_id]
