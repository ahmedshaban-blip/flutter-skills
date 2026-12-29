"""PL-02, PL-04 to PL-09: what the platform lets in and out of the app."""

import re

from catalog import make
from parsers import dig, plist

QUERY_PARAM = re.compile(r"queryParameters\[\s*['\"]([^'\"]+)['\"]\s*\]")
SINK = re.compile(r"(?:Uri\.parse|launchUrl|loadRequest|File\(|WebViewController)")
CHANNEL = re.compile(r"addJavaScriptChannel\s*\(")
SCHEME_ENTRY = re.compile(r"<string>([^<]+)</string>")
SENSITIVE_SCREEN = re.compile(r"(?i)(token|password|card|otp|secret|iban)")
SCREENSHOT_GUARD = re.compile(r"(?i)(FLAG_SECURE|setFlags|isSecure|preventScreenCapture|"
                              r"screenProtection|FLAG_SECURE_SCREEN)")
NOTIFICATION = re.compile(r"(?i)(FlutterLocalNotificationsPlugin|AndroidNotificationDetails|"
                          r"UNNotificationRequest)")
NOTIFICATION_BODY = re.compile(r"(?i)body:\s*(?:\$?\w*)(token|otp|code|password|card|message)")
CLIPBOARD = re.compile(r"Clipboard\.setData\(\s*ClipboardData\(\s*text:\s*(.+)\)")
CLIPBOARD_SECRET = re.compile(r"(?i)(token|secret|password|otp|card|key)")
FILE_PATH_WIDE = re.compile(r"<(root-path|external-path|external-files-path|files-path)\b[^>]*path\s*=\s*[\"'](\.|/)")


def pl02(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        match = QUERY_PARAM.search(text)
        if not match or not SINK.search(text):
            continue
        number = _line_of(text, "queryParameters")
        out.append(make("PL-02", severity="High", confidence="suspected",
                        title="Link parameter used as a destination: %s" % match.group(1),
                        note="Confirm there is no allow-list between the parameter and the sink.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": text.splitlines()[number - 1].strip()}]))
    return out


def pl04(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            if not CHANNEL.search(line):
                continue
            out.append(make("PL-04", severity="High", confidence="verified",
                            title="JavaScript channel exposed to page content",
                            note="Read the handler: confirm it can do more than read data the page may have.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def pl05(project):
    out = []
    for path in project.files():
        name = path.name
        if name.endswith(".entitlements"):
            text = project.text(path)
            if "applinks:" in text and "*" in text:
                out.append(make("PL-05", severity="Medium", confidence="suspected",
                                title="Associated domain with a wildcard",
                                evidence=[{"file": project.rel(path), "line": _line_of(text, "applinks:"),
                                           "redacted": "applinks: with a wildcard"}]))
        if name == "Info.plist":
            data = plist(path.read_bytes()) if path.exists() else {}
            schemes = dig(data, "CFBundleURLTypes")
            if not isinstance(schemes, list):
                continue
            for item in schemes:
                names = item.get("CFBundleURLSchemes") if isinstance(item, dict) else None
                if names and any(len(scheme) <= 4 for scheme in names):
                    out.append(make("PL-05", severity="Medium", confidence="suspected",
                                    title="Very short custom URL scheme",
                                    note="A short scheme is easy for another app to claim.",
                                    evidence=[{"file": project.rel(path),
                                               "line": _line_of(project.text(path), "CFBundleURLSchemes"),
                                               "redacted": "CFBundleURLSchemes"}]))
    return out


def pl06(project):
    guarded = any(SCREENSHOT_GUARD.search(project.text(path)) for path in project.dart())
    guarded = guarded or any(SCREENSHOT_GUARD.search(project.text(path))
                             for path in project.with_suffix(".kt", ".java", ".swift"))
    if guarded:
        return []
    for path in project.dart():
        text = project.text(path)
        if not SENSITIVE_SCREEN.search(text) or "Text(" not in text:
            continue
        return [make("PL-06", severity="Medium", confidence="suspected",
                     title="Screen showing a credential with no screenshot protection anywhere",
                     note="Confirm this screen can be captured; no FLAG_SECURE or iOS guard exists in the project.",
                     evidence=[{"file": project.rel(path), "line": _line_of(text, "token"),
                                "redacted": "sensitive text with no screenshot guard"}])]
    return []


def pl07(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not NOTIFICATION.search(text):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if not NOTIFICATION_BODY.search(line):
                continue
            out.append(make("PL-07", severity="High", confidence="verified",
                            title="Sensitive value in a notification body",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def pl08(project):
    out = []
    for path in project.dart():
        for number, line in enumerate(project.lines(path), 1):
            match = CLIPBOARD.search(line)
            if not match or not CLIPBOARD_SECRET.search(match.group(1)):
                continue
            out.append(make("PL-08", severity="Medium", confidence="verified",
                            title="Credential copied to the clipboard",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": "Clipboard.setData(***)"}]))
    return out

def pl09(project):
    out = []
    for path in project.with_suffix(".xml"):
        text = project.text(path)
        for number, line in enumerate(text.splitlines(), 1):
            if not FILE_PATH_WIDE.search(line):
                continue
            out.append(make("PL-09", severity="Medium", confidence="verified",
                            title="Provider path reaches the whole storage root",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line.lower():
            return number
    return 1


RUNNERS = {"PL-02": pl02, "PL-04": pl04, "PL-05": pl05, "PL-06": pl06,
           "PL-07": pl07, "PL-08": pl08, "PL-09": pl09}
