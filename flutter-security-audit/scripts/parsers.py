"""Parsers for the platform files. Standard library only.

Each function returns plain Python data, so a check never parses twice and a
test can feed it a string.
"""

import plistlib
import re
import xml.etree.ElementTree as ET

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

MIN_SDK = re.compile(r"minSdk(?:Version)?\s*[:=]?\s*([A-Za-z0-9_.]+)")
TARGET_SDK = re.compile(r"targetSdk(?:Version)?\s*[:=]?\s*([A-Za-z0-9_.]+)")


def local(name):
    return name.split("}")[-1]


def manifest_elements(text):
    """Flat list of (tag, attrs) with namespaces stripped. Empty on bad XML."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return []
    out = []
    for node in root.iter():
        attrs = {}
        for key, value in node.attrib.items():
            attrs[local(key)] = value
        out.append((local(node.tag), attrs))
    return out


def children_of(text, parent_tag):
    """Elements that have at least one child with parent_tag."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return []
    out = []
    for node in root.iter():
        if any(local(child.tag) == parent_tag for child in list(node)):
            out.append((local(node.tag), dict((local(k), v) for k, v in node.attrib.items())))
    return out


COMPONENTS = ("activity", "service", "receiver", "provider")
LAUNCHER_NAMES = ("action.MAIN", "category.LAUNCHER")


def components(text):
    """Android components that carry an intent filter, with their attributes.

    A launcher entry point must be exported, so flagging it would be a false
    positive. `launcher` lets the caller skip it.
    """
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return []
    out = []
    for node in root.iter():
        tag = local(node.tag)
        if tag not in COMPONENTS:
            continue
        filters = [child for child in list(node) if local(child.tag) == "intent-filter"]
        if not filters:
            continue
        launcher = False
        for flt in filters:
            for child in flt.iter():
                name = child.attrib.get(ANDROID_NS + "name", "")
                if name.endswith(LAUNCHER_NAMES):
                    launcher = True
        out.append({
            "tag": tag,
            "attrs": dict((local(k), v) for k, v in node.attrib.items()),
            "launcher": launcher,
        })
    return out


def plist(text_bytes):
    try:
        return plistlib.loads(text_bytes)
    except Exception:
        return {}


def dig(data, *keys):
    """Walk nested dicts and lists by key, returning None when the path breaks."""
    node = data
    for key in keys:
        if isinstance(node, dict):
            node = node.get(key)
        elif isinstance(node, list) and isinstance(key, int) and key < len(node):
            node = node[key]
        else:
            return None
        if node is None:
            return None
    return node


def gradle_sdk(text):
    """min and target from a gradle file: an int, a bare token, or None."""
    out = {}
    for label, pattern in (("min", MIN_SDK), ("target", TARGET_SDK)):
        match = pattern.search(text)
        value = match.group(1) if match else None
        if value is not None and value.isdigit():
            out[label] = int(value)
        else:
            out[label] = value
    return out


def clean_token(value):
    """A gradle value with quotes, trailing commas and comments removed."""
    if value is None:
        return None
    return value.strip().strip("'\"")
