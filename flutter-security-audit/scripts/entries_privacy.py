"""Catalogue entries: privacy."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "PV-01": (
        "Permission requested with no matching use", "MASVS-PRIVACY-1", "MASWE-0066",
        "M6", "MAS-P", "privacy", "Medium",
        "The app asks for access it does not need, and holds it once granted.",
        "Remove the permission, or add the code path that justifies it.",
    ),
    "PV-02": (
        "Ads or analytics SDK initialized before consent", "MASVS-PRIVACY-1", "MASWE-0066",
        "M6", "MAS-P", "privacy", "High",
        "Data leaves the device before the user agreed to it.",
        "Initialize the SDK after the consent gate, and gate every collection on it.",
    ),
    "PV-03": (
        "Identifier used to link a user across sessions", "MASVS-PRIVACY-2", "MASWE-0068",
        "M6", "MAS-P", "privacy", "Medium",
        "The app builds a stable identifier the user cannot reset.",
        "Use a per-install random identifier, and drop the advertising id unless ads need it.",
    ),
    "PV-04": (
        "Data collection not matching the store declaration", "MASVS-PRIVACY-3", "MASWE-0073",
        "M6", "MAS-P", "privacy", "Medium",
        "The store listing says one thing and the code does another.",
        "Read the declaration against the code, and correct whichever is wrong.",
    ),
    "PV-05": (
        "No in-app path to delete or export the user's data", "MASVS-PRIVACY-4", "MASWE-0076",
        "M6", "MAS-P", "privacy", "Low",
        "The user cannot exercise control over data the app keeps.",
        "Add a delete and an export path that reach the server and the local store.",
    ),
}

CHECKS = build(_RAW)
