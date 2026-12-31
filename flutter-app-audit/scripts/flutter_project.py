"""Read a Flutter project's manifest, packages, tests, localization and flavors.

Pure reads: no writes, no state, standard library only. Used by detect.py.
"""

import json
import re
from pathlib import Path

SKIP = {".git", "build", ".dart_tool", "node_modules", ".gradle", "Pods", ".idea",
        ".agent", ".audit", ".symlinks", "ephemeral"}


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def files(root, suffixes):
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in suffixes and not (set(path.parts) & SKIP):
            yield path


def first(pattern, text, group=1):
    match = re.search(pattern, text)
    return match.group(group) if match else ""


def pubspec(path):
    out = {"name": "", "environment": {}, "dependencies": {}, "dev_dependencies": {},
           "dependency_overrides": {}, "assets": [], "fonts": []}
    section, block = None, {}
    for raw in read(path).splitlines():
        line = raw.split(" #")[0].rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        indent, body = len(line) - len(line.lstrip()), line.strip()
        if indent and body in ("assets:", "fonts:"):
            section = body[:-1]
            continue
        if indent == 0:
            if block and section in out:
                out[section].update(block)
            block = {}
            if body.endswith(":"):
                section = body[:-1].strip()
                continue
            key, _, value = body.partition(":")
            if key.strip() == "name":
                out["name"] = value.strip().strip("'\"")
            section = None
            continue
        if section in ("dependencies", "dev_dependencies", "dependency_overrides"):
            if indent == 2 and not body.startswith("-"):
                key, _, value = body.partition(":")
                block[key.strip()] = [value.strip().strip("'\"") or "any", "pub"]
            elif indent >= 4 and block:
                last = list(block)[-1]
                if body.startswith(("git:", "path:")):
                    block[last][1] = body.split(":")[0]
        elif section == "environment" and indent == 2:
            key, _, value = body.partition(":")
            out["environment"][key.strip()] = value.strip().strip("'\"")
        elif section == "assets" and body.startswith("- "):
            out["assets"].append(body[2:].strip().strip("'\""))
        elif section == "fonts" and body.startswith("- family:"):
            out["fonts"].append(body.split(":", 1)[1].strip().strip("'\""))
    if block and section in out:
        out[section].update(block)
    return out


def packages(root):
    found = []
    for path in files(root, {".yaml"}):
        if path.name != "pubspec.yaml" or len(path.relative_to(root).parts) > 4:
            continue
        rel = path.parent.relative_to(root)
        if "example" in rel.parts:
            kind = "example"
        elif (path.parent / "android").is_dir() or (path.parent / "ios").is_dir():
            kind = "app"
        else:
            kind = "package"
        found.append({"path": str(rel) or ".", "name": pubspec(path)["name"] or str(rel), "kind": kind})
    return sorted(found, key=lambda item: item["path"])


def tests(root):
    out = {"dirs": [], "files": 0, "unit": 0, "widget": 0, "golden": 0, "integration": 0}
    for name in ("test", "integration_test"):
        base = root / name
        if not base.is_dir():
            continue
        out["dirs"].append(name)
        for path in sorted(base.rglob("*_test.dart")):
            text = read(path)
            out["files"] += 1
            out["unit"] += 1 if re.search(r"(?<![\w.])test\(", text) else 0
            out["widget"] += 1 if "testWidgets(" in text else 0
            out["golden"] += 1 if "matchesGoldenFile" in text else 0
            out["integration"] += 1 if name == "integration_test" else 0
    return out


def l10n(root):
    info = {"enabled": False, "config": (root / "l10n.yaml").is_file(), "template": "",
            "arb": [], "missing": {}, "missing_total": {}, "extra": {}}
    arb = {}
    for path in files(root, {".arb"}):
        try:
            arb[str(path.relative_to(root))] = sorted(json.loads(read(path)).keys())
        except ValueError:
            continue
    if not arb:
        return info
    template = first(r"template-arb-file:\s*(\S+)", read(root / "l10n.yaml")) if info["config"] else ""
    base = next((path for path in arb if template and path.endswith(template)),
                max(arb, key=lambda path: len(arb[path])))
    info["template"] = base
    info["enabled"] = True
    info["arb"] = [{"file": path, "keys": len(keys)} for path, keys in sorted(arb.items())]
    # `@key` entries are placeholder metadata for the template, not strings the
    # user sees, so a translation file that omits them is complete.
    def user_keys(values):
        return {value for value in values if not value.startswith("@")}

    for path, keys in sorted(arb.items()):
        if path == base:
            continue
        missing = sorted(user_keys(arb[base]) - user_keys(keys))
        if missing:
            info["missing"][path] = missing[:20]
            info["missing_total"][path] = len(missing)
        if user_keys(keys) - user_keys(arb[base]):
            info["extra"][path] = sorted(user_keys(keys) - user_keys(arb[base]))[:20]
    return info
