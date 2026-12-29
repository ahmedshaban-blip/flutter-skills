"""Catalogue entries: network."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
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
    "NW-04": (
        "Pinning claimed but absent, or a pin with no update path", "MASVS-NETWORK-2",
        "MASWE-0028", "M5", "MAS-L2", "network", "Medium",
        "Either the claim is false, or the app stops working the day the certificate rotates.",
        "Pin the key, not the leaf, with a backup pin and a documented rotation.",
    ),
    "NW-05": (
        "Server error text or a stack trace shown to the user", "MASVS-CODE-4", "MASWE-0050",
        "M5", "MAS-L1", "network", "Low",
        "The message tells an attacker how the backend is built and fails.",
        "Show a fixed message, and keep the detail in the log.",
    ),
}

CHECKS = build(_RAW)
