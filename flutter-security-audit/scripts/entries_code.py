"""Catalogue entries: code quality and dependencies."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "CD-01": (
        "Target SDK below the platform requirement", "MASVS-CODE-1", "MASWE-0042", "M8",
        "MAS-L1", "code", "High",
        "The store rejects the upload, and the app runs without the platform's newer protections.",
        "Raise targetSdk to the baseline, then re-run the audit.",
    ),
    "CD-02": (
        "No mechanism to enforce an update", "MASVS-CODE-2", "MASWE-0043", "M8",
        "MAS-L2", "code", "Medium",
        "A security fix cannot reach a user who never updates.",
        "Add a version check against your own endpoint, with a blocking screen for the minimum version.",
    ),
    "CD-03": (
        "Dependency with a known advisory", "MASVS-CODE-3", "MASWE-0044", "M2",
        "MAS-L1", "code", "High",
        "A published vulnerability in a package the app ships.",
        "Upgrade past the fixed version, or remove the package.",
    ),
    "CD-04": (
        "Unpinned git or path dependency", "MASVS-CODE-3", "MASWE-0044", "M2",
        "MAS-L1", "code", "Medium",
        "The code that ships can change without a review.",
        "Pin the dependency to a commit or a tag.",
    ),
    "CD-05": (
        "Untrusted input reaching a sink", "MASVS-CODE-4", "MASWE-0050", "M4",
        "MAS-L1", "code", "High",
        "A link, a response or a file parameter becomes markup, a query, or a path.",
        "Validate and encode at the sink, and keep the allow-list in one place.",
    ),
    "CD-06": (
        "Dynamic code loading from outside the app bundle", "MASVS-CODE-4", "MASWE-0049",
        "M4", "MAS-L1", "code", "High",
        "Code the app never shipped runs with the app's permissions.",
        "Remove it, or restrict it to a signed, verified bundle.",
    ),
    "CD-07": (
        "Untrusted JSON turned into behaviour", "MASVS-CODE-4", "MASWE-0050", "M4",
        "MAS-L1", "code", "Medium",
        "A server field decides a URL, a route or a feature flag with no allow-list.",
        "Validate the field against the values the app accepts.",
    ),
}

CHECKS = build(_RAW)
