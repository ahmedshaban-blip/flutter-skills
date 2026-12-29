"""Catalogue entries: storage."""

from fields import build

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
    "ST-03": (
        "Token or personal data in plain preferences or a plain file", "MASVS-STORAGE-1",
        "MASWE-0001", "M9", "MAS-L2", "storage", "High",
        "Another app, a rooted device, or a backup can read the value.",
        "Move the value to the platform keystore through flutter_secure_storage.",
    ),
    "ST-04": (
        "Secure storage configured weaker than the data needs", "MASVS-STORAGE-1",
        "MASWE-0003", "M9", "MAS-L2", "storage", "Medium",
        "The key that protects the data is available when the device is locked, or resets to nothing.",
        "Set the iOS accessibility to first_unlock_this_device or stricter, and turn resetOnError off.",
    ),
    "ST-05": (
        "Local database or cache with personal data and no encryption", "MASVS-STORAGE-1",
        "MASWE-0001", "M9", "MAS-L2", "storage", "High",
        "Every row is readable by anything that reaches the app's files.",
        "Encrypt the database, or keep personal data out of it.",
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
    "ST-08": (
        "HTTP cache written to disk with its authorization header", "MASVS-STORAGE-2",
        "MASWE-0001", "M9", "MAS-L2", "storage", "High",
        "A credential sits in a cache file after the session it belonged to ended.",
        "Use a cache that drops credentials, or keep the cache in memory.",
    ),
}

CHECKS = build(_RAW)
