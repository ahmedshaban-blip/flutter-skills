"""Catalogue entries: platform interaction."""

from fields import build

# title, control, MASWE, Top 10, profile, group, default severity, impact, fix
_RAW = {
    "PL-01": (
        "Exported component with no permission", "MASVS-PLATFORM-1", "MASWE-0032", "M8",
        "MAS-L1", "platform", "High",
        "Another app on the device can start the component and act through it.",
        "Set android:exported to false, or guard the component with the narrowest permission.",
    ),
    "PL-02": (
        "Deep link or intent parameter used with no validation", "MASVS-PLATFORM-1",
        "MASWE-0029", "M4", "MAS-L1", "platform", "High",
        "A crafted link steers the app to a host, a file or a screen it did not intend.",
        "Allow-list the host and the routes, and never trust a parameter as a destination.",
    ),
    "PL-03": (
        "WebView with unrestricted JavaScript and any host allowed", "MASVS-PLATFORM-2",
        "MASWE-0035", "M8", "MAS-L1", "platform", "High",
        "A page the app does not control can run script inside it and reach what the WebView reaches.",
        "Restrict the navigation delegate to the app's own hosts.",
    ),
    "PL-04": (
        "JavaScript channel handing native capability to page content", "MASVS-PLATFORM-2",
        "MASWE-0033", "M8", "MAS-L1", "platform", "High",
        "Any page loaded in that WebView can call the native side through the channel.",
        "Keep the channel to data the page may have, and validate every message.",
    ),
    "PL-05": (
        "iOS URL scheme or associated domain wider than the flows need", "MASVS-PLATFORM-1",
        "MASWE-0029", "M8", "MAS-L1", "platform", "Medium",
        "Another app can claim the scheme, or a link opens a flow it should not.",
        "Narrow the scheme to the flows the app owns, and use associated domains where possible.",
    ),
    "PL-06": (
        "Sensitive screen with no screenshot protection", "MASVS-PLATFORM-3", "MASWE-0038",
        "M6", "MAS-L2", "platform", "Medium",
        "The screen is captured in the app switcher and by any screen recorder.",
        "Set FLAG_SECURE on Android and cover the view when the app resigns active on iOS.",
    ),
    "PL-07": (
        "Code or personal data in a notification body", "MASVS-PLATFORM-3", "MASWE-0037",
        "M6", "MAS-L1", "platform", "High",
        "The notification shows on a locked screen to whoever is holding it.",
        "Show a neutral line, and keep the code inside the app.",
    ),
    "PL-08": (
        "Credential written to the clipboard", "MASVS-PLATFORM-1", "MASWE-0030", "M9",
        "MAS-L1", "platform", "Medium",
        "Every app on the device can read the clipboard.",
        "Do not copy the secret; if it must be copied, clear it after a short delay and flag it sensitive.",
    ),
    "PL-09": (
        "FileProvider or content provider path wider than the app needs", "MASVS-PLATFORM-2",
        "MASWE-0034", "M8", "MAS-L1", "platform", "Medium",
        "A path outside the app's own files becomes reachable through the provider.",
        "Narrow the path to the directory the share needs.",
    ),
}

CHECKS = build(_RAW)
