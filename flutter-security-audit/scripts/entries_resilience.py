"""Catalogue entries: resilience."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "RS-01": (
        "Release build without obfuscation", "MASVS-RESILIENCE-3", "MASWE-0059", "M7",
        "MAS-R", "resilience", "Medium",
        "Symbol names ship in the binary, so reading the app's structure takes minutes.",
        "Add --obfuscate and --split-debug-info to the release command and keep the symbols.",
    ),
    "RS-02": (
        "Debug artifact reaching release", "MASVS-RESILIENCE-4", "MASWE-0061", "M7",
        "MAS-R", "resilience", "Low",
        "A debug switch or a test identifier ships to users.",
        "Remove the attribute, the banner, or the test identifier.",
    ),
    "RS-03": (
        "Release signed with the debug key, or a keystore in the repository", "MASVS-RESILIENCE-3",
        "MASWE-0061", "M7", "MAS-R", "resilience", "Critical",
        "Anyone can build an update the platform accepts as yours.",
        "Sign with a release key held outside the repository, and rotate what leaked.",
    ),
    "RS-04": (
        "No root or jailbreak signal", "MASVS-RESILIENCE-1", "MASWE-0051", "M7",
        "MAS-R", "resilience", "Low",
        "The app behaves the same on a device whose sandbox is already broken.",
        "Add a signal, and decide in the threat model what the app does when it fires.",
    ),
    "RS-05": (
        "No app integrity or attestation check", "MASVS-RESILIENCE-2", "MASWE-0056", "M7",
        "MAS-R", "resilience", "Low",
        "A repackaged build runs with the same server trust as the real one.",
        "Add Play Integrity or App Attest on the server side of the decision.",
    ),
}

CHECKS = build(_RAW)
