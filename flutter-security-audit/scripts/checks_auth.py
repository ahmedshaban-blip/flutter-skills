"""AU-01 to AU-06: who is allowed, what logout leaves, and what a link can open."""

import re

from catalog import make

LOCAL_ROLE = re.compile(r"(?i)getString\(\s*['\"](role|isAdmin|is_admin|plan|subscription|premium)")
ADMIN_BRANCH = re.compile(r"(?i)\b(admin|pro|premium|subscribed|paid)\b")
LOGOUT = re.compile(r"(?i)(Future<[^>]*>\s+|void\s+)?(signOut|logout|logOut)\s*\(")
CLEARS = re.compile(r"(?i)(\.clear\(|\.delete\(|\.remove\(|reset\(|invalidate|forgetKeys|clearAll|deleteAll|deleteKey|wipe)")
BIOMETRIC = re.compile(r"(?i)(local_auth|authenticate\()")
BIOMETRIC_RESULT = re.compile(r"(?i)(_?unlocked\s*=|setState\(|_authenticated\s*=)")
KEY_BINDING = re.compile(r"(?i)(deleteKey|deleteAll|deriveKey|encrypt\(|CryptoObject)")
REFRESH = re.compile(r"(?i)refreshToken")
REFRESH_GUARD = re.compile(r"(?i)(Completer|inFlight|_refreshing|_refreshFuture|synchronized)")
LINK_HANDLER = re.compile(r"(?i)(getInitialLink|uriLinkStream|onAppLink|AppLinks\(\)|uni_links)")
NAVIGATES = re.compile(r"(?i)(Navigator\.(push|pushNamed)|pushNamed\(|\.go\(|context\.go)")
SESSION_CHECK = re.compile(r"(?i)(isSignedIn|isAuthenticated|session|auth\.state|currentUser)")
SENSITIVE_ACTION = re.compile(r"(?i)(deleteAccount|changePassword|transfer|checkout|pay\()")


def au01(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not LOCAL_ROLE.search(text):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if not ADMIN_BRANCH.search(line) or "if" not in line:
                continue
            out.append(make("AU-01", severity="High", confidence="suspected",
                            title="Local value deciding what the user may do",
                            note="Confirm no server check enforces the same rule.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def au02(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        lines = text.splitlines()
        for number, line in enumerate(lines, 1):
            match = LOGOUT.search(line)
            if not match or not line.rstrip().endswith(("{", "=>", "async {")):
                continue
            body = "\n".join(lines[number - 1:number + 12])
            if CLEARS.search(body):
                continue
            out.append(make("AU-02", severity="High", confidence="suspected",
                            title="Logout that does not clear stored session state",
                            note="Read the method: confirm the token, the cache or the push registration survives.",
                            evidence=[{"file": project.rel(path), "line": number,
                                       "redacted": line.strip()}]))
    return out


def au03(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not BIOMETRIC.search(text) or not BIOMETRIC_RESULT.search(text):
            continue
        if KEY_BINDING.search(text):
            continue
        number = _line_of(text, "authenticate(")
        out.append(make("AU-03", severity="Medium", confidence="suspected",
                        title="Biometric check that only flips a boolean",
                        note="Confirm the data behind the screen is readable without passing the check.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
    return out


def au04(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not REFRESH.search(text) or REFRESH_GUARD.search(text):
            continue
        number = _line_of(text, "refreshToken")
        out.append(make("AU-04", severity="Medium", confidence="suspected",
                        title="Refresh with no single-flight guard",
                        note="Confirm two parallel requests can each start a refresh.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
    return out


def au05(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not LINK_HANDLER.search(text) or not NAVIGATES.search(text):
            continue
        if SESSION_CHECK.search(text):
            continue
        number = _line_of(text, "link")
        out.append(make("AU-05", severity="High", confidence="suspected",
                        title="Deep link routed with no session check in the handler",
                        note="Confirm the destination renders data without a session.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
    return out


def au06(project):
    out = []
    for path in project.dart():
        text = project.text(path)
        if not SENSITIVE_ACTION.search(text) or BIOMETRIC.search(text):
            continue
        number = _line_of(text, "account")
        out.append(make("AU-06", severity="Medium", confidence="suspected",
                        title="Sensitive action with no re-authentication in the same file",
                        note="Confirm nothing upstream asks for the device credential.",
                        evidence=[{"file": project.rel(path), "line": number,
                                   "redacted": _at(text, number)}]))
        break
    return out


def _at(text, number):
    lines = text.splitlines()
    if 1 <= number <= len(lines):
        return lines[number - 1].strip()
    return ""


def _line_of(text, needle):
    for number, line in enumerate(text.splitlines(), 1):
        if needle in line.lower():
            return number
    return 1


RUNNERS = {"AU-01": au01, "AU-02": au02, "AU-03": au03, "AU-04": au04, "AU-05": au05, "AU-06": au06}
