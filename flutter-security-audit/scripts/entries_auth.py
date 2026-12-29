"""Catalogue entries: authentication and authorization."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "AU-01": (
        "Client-side check standing in for a server rule", "MASVS-AUTH-1", "MASWE-0018",
        "M3", "MAS-L1", "auth", "High",
        "The gated action is reachable by anyone who edits the app or calls the endpoint.",
        "Enforce the rule on the server, and treat the client check as presentation only.",
    ),
    "AU-02": (
        "Logout leaves the session alive somewhere", "MASVS-AUTH-3", "MASWE-0024", "M3",
        "MAS-L1", "auth", "High",
        "The next person to hold the device is still signed in.",
        "Clear the token, the cache and the push registration in the same logout path.",
    ),
    "AU-03": (
        "Local authentication that only hides a screen", "MASVS-AUTH-2", "MASWE-0020", "M3",
        "MAS-L2", "auth", "Medium",
        "The data is readable without passing the gate.",
        "Bind the key to the biometric check so the data cannot be decrypted without it.",
    ),
    "AU-04": (
        "Token refresh with no single-flight guard, or a refresh token in weak storage",
        "MASVS-AUTH-3", "MASWE-0024", "M3", "MAS-L1", "auth", "Medium",
        "Parallel requests each refresh, sessions collide, or the refresh token is readable.",
        "Guard the refresh with one in-flight future, and keep the refresh token in the keystore.",
    ),
    "AU-05": (
        "Deep link reaching an authenticated screen with no session check", "MASVS-PLATFORM-1",
        "MASWE-0029", "M3", "MAS-L1", "auth", "High",
        "A link from anywhere opens a screen that assumed a signed-in user.",
        "Check the session on the route, and validate the link parameters before use.",
    ),
    "AU-06": (
        "No step-up authentication for a sensitive action", "MASVS-AUTH-3", "MASWE-0023",
        "M3", "MAS-L2", "auth", "Medium",
        "A borrowed unlocked device can complete the action.",
        "Ask for the device credential or biometrics before the action.",
    ),
}

CHECKS = build(_RAW)
