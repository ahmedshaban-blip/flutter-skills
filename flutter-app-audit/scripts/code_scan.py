"""Deterministic scans over a Flutter project's Dart and configuration files.

Area signals per file, secret candidates by location only, duplicate blocks,
files nothing references, and the release configuration. Standard library only.
"""

import hashlib
import re
from pathlib import Path

from flutter_project import files, first, read

TEXT = {".dart", ".yaml", ".yml", ".json", ".gradle", ".kts", ".plist", ".xml", ".env", ".md"}
SECRETS = [
    ("google-api-key", r"AIza[0-9A-Za-z_\-]{30,}"),
    ("aws-access-key", r"AKIA[0-9A-Z]{16}"),
    ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("slack-token", r"xox[baprs]-[0-9A-Za-z\-]{10,}"),
    ("stripe-key", r"(?:sk|pk)_(?:live|test)_[0-9A-Za-z]{16,}"),
    ("jwt", r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),
    ("assigned-secret", r"(?i)\b(api[_-]?key|secret|token|password|passwd|pwd)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
]
AREAS = {
    "storage": r"shared_preferences|flutter_secure_storage|\bhive\b|sqflite|\bdrift\b|\bisar\b|path_provider|getApplicationDocumentsDirectory",
    "network": r"package:http/|package:dio/|package:chopper/|graphql|WebSocket|Uri\.parse|http\.(?:get|post)\(",
    "auth": r"firebase_auth|signIn|signOut|refreshToken|accessToken|OAuth|\bjwt\b",
    "webview": r"webview_flutter|WebViewController|JavaScriptMode|navigationDelegate",
    "logging": r"\bprint\(|debugPrint\(|developer\.log\(",
    "permissions": r"permission_handler|requestPermission|Permission\.",
    "l10n": r"\bText\(|\blabelText:|\bhintText:|\bTextSpan\(|\bmessage:|\blabel:|\btooltip:",
    "data": r"onUpgrade|onCreate\(|schemaVersion|migration|backup|restore",
    "size": r"Image\.asset|FontLoader|rootBundle|assets/",
    "release": r"kDebugMode|kReleaseMode|flavor|buildConfig|dart-define",
    "crypto": r"\bencrypt|\bdecrypt|\bAES\b|\bsha1\b|\bmd5\b|\bcipher\b",
}


INTERPOLATION = re.compile(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*")
USER_TEXT = re.compile(r"[A-Za-z\u0600-\u06FF]{2,}")
LITERAL = re.compile(
    r"(?:Text\(\s*|labelText:\s*|hintText:\s*|message:\s*|label:\s*|text:\s*|tooltip:\s*)"
    r"['\"]([^'\"]*)['\"]")
STRING_CONST = re.compile(r"const\s+String\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*['\"]([^'\"]*)['\"]")


def hardcoded_lines(text):
    """Literals that put real copy on screen.

    Only the literal is judged, not the line around it. A literal made only of
    an interpolation (`Text('$count')`) carries a value, not translatable text,
    so it is not a hardcoded-string finding. Real copy that happens to start
    with an interpolation still counts. The shapes are `Text('...')`, the three
    field labels, `Tooltip(message:)`, `IconButton(tooltip:)`, `Semantics(label:)`, `TextSpan(text:)`,
    and a `const String` that a `Text` uses.
    """
    total = 0
    for match in LITERAL.finditer(text):
        if USER_TEXT.search(INTERPOLATION.sub(" ", match.group(1))):
            total += 1
    for name, value in STRING_CONST.findall(text):
        if not USER_TEXT.search(INTERPOLATION.sub(" ", value)):
            continue
        if re.search(r"Text\(\s*%s\s*[,)]" % re.escape(name), text):
            total += 1
    return total


def dart_files(root):
    return [path for path in files(root, {".dart"}) if "lib" in path.parts and "test" not in path.parts]


def signals(root, darts):
    out = []
    for path in darts:
        text = read(path)
        areas = sorted(name for name, pattern in AREAS.items() if re.search(pattern, text))
        if areas:
            out.append({"file": str(path.relative_to(root)), "lines": text.count("\n") + 1, "areas": areas})
    out.sort(key=lambda item: (-item["lines"], item["file"]))
    return {"scanned": len(darts), "files": out[:300]}


def secrets(root):
    found = []
    for path in files(root, TEXT):
        if path.name.endswith(".lock") or path.stat().st_size > 400000:
            continue
        for number, line in enumerate(read(path).splitlines(), 1):
            name = next((name for name, pattern in SECRETS if re.search(pattern, line)), "")
            if name:
                found.append({"file": str(path.relative_to(root)), "line": number, "pattern": name})
    return sorted(found, key=lambda item: (item["file"], item["line"]))[:50]


def duplicates(root, darts, window=8):
    blocks = {}
    for path in darts:
        lines = [re.sub(r"\s+", " ", line).strip() for line in read(path).splitlines()]
        lines = [line for line in lines
                 if len(line) > 24
                 and not line.startswith(("//", "import ", "export ", "part "))]
        for index in range(len(lines) - window + 1):
            digest = hashlib.sha1("\n".join(lines[index:index + window]).encode()).hexdigest()
            entry = blocks.setdefault(digest, {"files": set(), "sample": lines[index]})
            entry["files"].add(str(path.relative_to(root)))
    merged = {}
    for item in blocks.values():
        if len(item["files"]) < 2:
            continue
        key = tuple(sorted(item["files"]))
        entry = merged.setdefault(key, {"lines": window, "files": list(key),
                                        "blocks": 0, "sample": item["sample"][:80]})
        entry["blocks"] += 1
    return sorted(merged.values(), key=lambda item: (-len(item["files"]), -item["blocks"]))[:20]


def unreferenced(root, darts, entrypoints):
    texts = {str(path.relative_to(root)): read(path) for path in darts}
    out = []
    for name, text in texts.items():
        if name in entrypoints:
            continue
        stem = name.rsplit("/", 1)[-1][:-5]
        if not any(stem in other and other != name for other in texts.values()):
            out.append(name)
    return sorted(out)[:20]


def release(root):
    gradle = root / "android" / "app" / "build.gradle"
    if not gradle.is_file():
        gradle = root / "android" / "app" / "build.gradle.kts"
    text = read(gradle) if gradle.is_file() else ""
    workflows = []
    folder = root / ".github" / "workflows"
    for path in sorted(folder.glob("*.yml")) if folder.is_dir() else []:
        workflows.append({"file": path.name,
                          "release": bool(re.search(r"flutter build (apk|appbundle|ipa|web)", read(path)))})
    ios = root / "ios"
    return {
        "android": {
            "application_id": first(r"applicationId\s*=?\s*[\"']([^\"']+)", text),
            "min_sdk": first(r"minSdk(?:Version)?\s*=?\s*([\w.]+)", text),
            "target_sdk": first(r"targetSdk(?:Version)?\s*=?\s*([\w.]+)", text),
            "key_properties": (root / "android" / "key.properties").is_file() or "key.properties" in text,
            "debug_signed_release": bool(re.search(r"release\s*\{[^}]*signingConfig\s*=?\s*signingConfigs\.debug", text, re.S)),
        },
        "ios": {
            "deployment_target": first(r"platform :ios,\s*'([^']+)'", read(ios / "Podfile")),
            "privacy_manifest": any(path.name == "PrivacyInfo.xcprivacy" for path in ios.rglob("*")) if ios.is_dir() else False,
        },
        "workflows": workflows,
    }


def block(text, name):
    start = text.find(name)
    if start < 0:
        return ""
    depth, out = 0, []
    for char in text[start + len(name):]:
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                break
        out.append(char)
    return "".join(out)


def flavors(root, entrypoints):
    names = set()
    gradle = root / "android" / "app" / "build.gradle"
    if not gradle.is_file():
        gradle = root / "android" / "app" / "build.gradle.kts"
    names.update(re.findall(r"^\s*(\w+)\s*\{", block(read(gradle), "productFlavors"), re.M))
    schemes = root / "ios" / "Runner.xcodeproj" / "xcshareddata" / "xcschemes"
    if schemes.is_dir():
        names.update(path.stem for path in sorted(schemes.glob("*.xcscheme")))
    names.update(Path(name).stem.split("_", 1)[1] for name in entrypoints if "_" in Path(name).stem)
    return sorted(names)
