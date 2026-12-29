"""Catalogue metadata: one entry per check, plus the standard's fixed facts.

Nothing here decides a verdict. The entry supplies the IDs a finding must cite
and the default severity the agent moves by reachability.
"""

MASVS_VERSION = "2.1.0"

PROFILES = ["MAS-L1", "MAS-L2", "MAS-R", "MAS-P"]

GROUPS = ["storage", "network", "platform", "build"]

NOT_COVERED = [
    "cryptography (MASVS-CRYPTO-1, MASVS-CRYPTO-2)",
    "authentication and authorization (MASVS-AUTH-1 to 3)",
    "storage checks ST-03, ST-04, ST-05, ST-08",
    "platform checks PL-02, PL-04 to PL-09",
    "code quality and dependencies (MASVS-CODE-2 to 4)",
    "privacy (MASVS-PRIVACY-1 to 4)",
]

FIELDS = ("title", "control", "maswe", "top10", "profile", "group", "severity", "impact", "fix")

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "ST-01": (
        "Credential written into Dart source", "MASVS-STORAGE-1", "MASWE-0004", "M1", "MAS-L1",
        "storage", "Critical",
        "Anyone who unpacks the app can use the credential as the app's owner.",
        "Remove the value, load it from the build environment or the backend, then rotate it.",
    ),
    "ST-02": (
        "Secret material in the package", "MASVS-STORAGE-1", "MASWE-0004", "M1", "MAS-L1",
        "storage", "Critical",
        "A signing key or a build secret is readable by anyone with the repository.",
        "Add the file to .gitignore, remove it from the index, and rotate what it held.",
    ),
    "ST-06": (
        "Sensitive value reaching a log call", "MASVS-STORAGE-2", "MASWE-0005", "M9", "MAS-L1",
        "storage", "High",
        "The value lands in logcat or a crash report, where another app or a support tool reads it.",
        "Drop the value from the call, or guard the call with kDebugMode.",
    ),
    "ST-07": (
        "Android backup captures app data", "MASVS-STORAGE-2", "MASWE-0006", "M9", "MAS-L1",
        "storage", "Medium",
        "App data, tokens included, is copied off the device by auto backup.",
        "Set allowBackup to false, or add data extraction rules that exclude the sensitive files.",
    ),
    "NW-01": (
        "Cleartext traffic allowed", "MASVS-NETWORK-1", "MASWE-0026", "M5", "MAS-L1",
        "network", "High",
        "Anything on the network path can read and change what the app sends.",
        "Remove the cleartext flag, or narrow the config to the one domain that needs it.",
    ),
    "NW-02": (
        "Certificate validation disabled", "MASVS-NETWORK-1", "MASWE-0027", "M5", "MAS-L1",
        "network", "Critical",
        "Any certificate is accepted, so the traffic can be intercepted and rewritten.",
        "Delete the callback or the override and let the platform validate.",
    ),
    "NW-03": (
        "Plain HTTP endpoint", "MASVS-NETWORK-1", "MASWE-0026", "M5", "MAS-L1",
        "network", "High",
        "Requests to that host travel in the clear.",
        "Change the scheme to https in the constant or the flavor config.",
    ),
    "PL-01": (
        "Exported component with no permission", "MASVS-PLATFORM-1", "MASWE-0032", "M8", "MAS-L1",
        "platform", "High",
        "Another app on the device can start the component and act through it.",
        "Set android:exported to false, or guard the component with the narrowest permission.",
    ),
    "PL-03": (
        "WebView with unrestricted JavaScript and any host allowed",
        "MASVS-PLATFORM-2", "MASWE-0035", "M8", "MAS-L1", "platform", "High",
        "A page the app does not control can run script inside it and reach what the WebView reaches.",
        "Restrict the navigation delegate to the app's own hosts.",
    ),
    "RS-01": (
        "Release build without obfuscation", "MASVS-RESILIENCE-3", "MASWE-0059", "M7", "MAS-R",
        "build", "Medium",
        "Symbol names ship in the binary, so reading the app's structure takes minutes.",
        "Add --obfuscate and --split-debug-info to the release command and keep the symbols.",
    ),
    "RS-02": (
        "Debug artifact reaching release", "MASVS-RESILIENCE-4", "MASWE-0061", "M7", "MAS-R",
        "build", "Low",
        "A debug switch or a test identifier ships to users.",
        "Remove the attribute, the banner, or the test identifier.",
    ),
    "CD-01": (
        "Target SDK below the platform requirement", "MASVS-CODE-1", "MASWE-0042", "M8", "MAS-L1",
        "build", "High",
        "The store rejects the upload, and the app runs without the platform's newer protections.",
        "Raise targetSdk to the baseline, then re-run the audit.",
    ),
}

CHECKS = dict((key, dict(zip(FIELDS, value))) for key, value in _RAW.items())


def entry(check_id):
    return CHECKS[check_id]


def in_profiles(check_id, profiles):
    return CHECKS[check_id]["profile"] in profiles


def make(check_id, severity=None, confidence="verified", reach="release", title=None,
         impact=None, fix=None, evidence=None, note=None):
    """One finding, with the catalogue's IDs filled in."""
    item = CHECKS[check_id]
    return {
        "check": check_id,
        "title": title or item["title"],
        "severity": severity or item["severity"],
        "confidence": confidence,
        "reach": reach,
        "control": item["control"],
        "maswe": item["maswe"],
        "top10": item["top10"],
        "profile": item["profile"],
        "impact": impact or item["impact"],
        "fix": fix or item["fix"],
        "evidence": evidence or [],
        "note": note,
    }


def blocked(check_id, reason):
    return {"check": check_id, "blocked": True, "reason": reason}
