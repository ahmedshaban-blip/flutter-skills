"""PV-01 to PV-05: permissions, consent, identifiers, declarations, user control."""

import re

from catalog import make, skipped
from parsers import manifest_elements

DANGEROUS = {
    "android.permission.CAMERA": r"(?i)(camera|ImagePicker|takePicture)",
    "android.permission.RECORD_AUDIO": r"(?i)(microphone|record|AudioRecorder)",
    "android.permission.ACCESS_FINE_LOCATION": r"(?i)(location|geolocator|Geolocator)",
    "android.permission.ACCESS_COARSE_LOCATION": r"(?i)(location|geolocator|Geolocator)",
    "android.permission.READ_CONTACTS": r"(?i)contact",
    "android.permission.READ_SMS": r"(?i)\bsms\b",
    "android.permission.READ_PHONE_STATE": r"(?i)(phoneState|telephony)",
    "android.permission.BODY_SENSORS": r"(?i)(sensor|heartRate)",
}

ADS_INIT = re.compile(r"(?i)(MobileAds\.instance\.initialize|AppLovinSdk|LevelPlay|StartAppSDK)")
CONSENT = re.compile(r"(?i)(ConsentInformation|requestConsentInfoUpdate|UMP|consentManager|"
                     r"AppTrackingTransparency|requestTrackingAuthorization)")
TRACKING_ID = re.compile(r"(?i)(advertisingId|advertisingIdentifier|androidId|identifierForVendor)")
DELETE_PATH = re.compile(r"(?i)(deleteAccount|delete_account|deleteData|exportData|export_data|"
                         r"requestDeletion|gdpr)")


def pv01(project):
    out = []
    code = "\n".join(project.text(path) for path in project.dart())
    for path in project.manifests():
        text = project.text(path)
        for tag, attrs in manifest_elements(text):
            if tag != "uses-permission":
                continue
            name = attrs.get("name", "")
            pattern = DANGEROUS.get(name)
            if pattern is None or re.search(pattern, code):
                continue
            out.append(make("PV-01", severity="Medium", confidence="suspected",
                            title="Permission with no matching code: %s" % name.split(".")[-1],
                            note="Confirm nothing in the project needs it, then remove it.",
                            evidence=[{"file": project.rel(path), "line": _line_of(text, name),
                                       "redacted": name}]))
    return out


def pv02(project):
    ads = [path for path in project.dart() if ADS_INIT.search(project.text(path))]
    if not ads:
        return []
    if any(CONSENT.search(project.text(path)) for path in project.dart()):
        return []
    path = ads[0]
    return [make("PV-02", severity="High", confidence="suspected",
                 title="Ads SDK initialized with no consent gate in the project",
                 note="Confirm the SDK starts before any consent call; on a first run that is before the user agreed.",
                 evidence=[{"file": project.rel(path),
                            "line": _line_of(project.text(path), "initialize"), "redacted": "ads init"}])]


def pv03(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not TRACKING_ID.search(line):
                continue
            out.append(make("PV-03", severity="Medium", confidence="suspected",
                            title="Device identifier read for tracking",
                            note="Confirm the value is used to link a user across sessions.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def pv04(project):
    listing = getattr(project, "store_listing", None)
    if not listing:
        return [skipped("PV-04", "needs the store listing: pass --store-listing <path or url>")]
    return [skipped("PV-04", "listing supplied at %s; compare it with the code by hand" % listing)]


def pv05(project):
    for path in project.dart():
        if DELETE_PATH.search(project.text(path)):
            return []
    return [make("PV-05", severity="Low", confidence="suspected", reach="unknown",
                 title="No delete or export path for the user's data",
                 note="Confirm the app stores personal data and offers no control over it.",
                 evidence=[{"file": ".", "line": 0, "redacted": "no deleteAccount or exportData in the project"}])]


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return number
    return 1


RUNNERS = {"PV-01": pv01, "PV-02": pv02, "PV-03": pv03, "PV-04": pv04, "PV-05": pv05}
