#!/usr/bin/env python3
"""motion_preview.py - turn a motion plan into one self-contained HTML page, so
the motion can be watched and chosen before a line of Dart is written.

A proposal names a catalogue row (`row: "list.stagger"`) and the mode. The
duration, the curve and what reduced motion does come from
`references/catalogue.md`, read through the selector's own parser, so the page
can never state a timing the catalogue does not have. The proposal supplies only
the geometry: which blocks move, from where to where, and the stagger order.

Subcommands
  build   <spec.json> [-o OUT] [--open]   write the page
  check   <spec.json>                     validate and print what the page will show

The page carries the same numbers the Dart code will use: a cubic curve is
Flutter's Cubic(x1, y1, x2, y2) with the same four control points, and a spring
is the analytic solution of SpringSimulation(mass, stiffness, damping), not a
CSS approximation of one.

Exit codes
  0  ok
  2  the spec is wrong; the message names the field and what to put there
"""
import argparse
import difflib
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TEMPLATE = os.path.join(SKILL, "assets", "preview-template.html")

EXIT_BAD_SPEC = 2
CATALOGUE = {}

# Flutter's Curves, as the four control points of the Cubic each one is built
# from (packages/flutter/lib/src/animation/curves.dart). A CSS cubic-bezier
# with these numbers is the same curve, so the page and the app agree.
NAMED_CURVES = {
    "linear": (0.0, 0.0, 1.0, 1.0),
    "ease": (0.25, 0.1, 0.25, 1.0),
    "easeIn": (0.42, 0.0, 1.0, 1.0),
    "easeOut": (0.0, 0.0, 0.58, 1.0),
    "easeInOut": (0.42, 0.0, 0.58, 1.0),
    "fastOutSlowIn": (0.4, 0.0, 0.2, 1.0),
    "easeInCubic": (0.55, 0.055, 0.675, 0.19),
    "easeOutCubic": (0.215, 0.61, 0.355, 1.0),
    "easeInOutCubic": (0.645, 0.045, 0.355, 1.0),
    "easeInQuart": (0.895, 0.03, 0.685, 0.22),
    "easeOutQuart": (0.165, 0.84, 0.44, 1.0),
    "easeInQuint": (0.755, 0.05, 0.855, 0.06),
    "easeOutQuint": (0.23, 1.0, 0.32, 1.0),
    "easeInOutQuint": (0.86, 0.0, 0.07, 1.0),
    "easeOutBack": (0.175, 0.885, 0.32, 1.275),
    "easeInBack": (0.6, -0.28, 0.735, 0.045),
    "easeInOutBack": (0.68, -0.55, 0.265, 1.55),
    "easeOutExpo": (0.19, 1.0, 0.22, 1.0),
    "easeInOutSine": (0.445, 0.05, 0.55, 0.95),
}

MODES = ("calm", "medium", "bold")

# The catalogue writes Flutter's curves in short form; these are the same
# Curves members under their full names.
CATALOGUE_CURVES = {
    "outCubic": "easeOutCubic",
    "inCubic": "easeInCubic",
    "inOutCubic": "easeInOutCubic",
    "outQuint": "easeOutQuint",
    "inQuint": "easeInQuint",
    "outBack": "easeOutBack",
    "inBack": "easeInBack",
    "easeOut": "easeOut",
    "easeIn": "easeIn",
    "easeInOut": "easeInOut",
    "fastOutSlowIn": "fastOutSlowIn",
    "linear": "linear",
}
BLOCK_KINDS = (
    "bar", "heading", "text", "metric", "card", "row", "chips",
    "field", "button", "divider", "space", "image", "logo",
)
COLORS = ("surface", "surfaceAlt", "text", "muted", "accent", "onAccent", "border")
TYPE_ROLES = ("display", "title", "body", "label")
RADII = ("card", "button")
MOTION_KEYS = ("duration", "curve", "from", "to", "stagger", "staggerMax", "holdMs")
PROPOSAL_KEYS = (
    "id", "name", "row", "interaction", "mode", "why", "targets", "motion", "exit", "reduced",
)
SPRING_TOLERANCE = 1e-3


class SpecError(Exception):
    """One or more problems in the spec, each naming the field it is about."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("\n".join(self.problems))


# ---------------------------------------------------------------- curves

def _bezier(a, b, u):
    m = 1.0 - u
    return 3.0 * a * m * m * u + 3.0 * b * m * u * u + u * u * u


def cubic_value(points, t):
    """Flutter's Cubic.transform: bisect the x polynomial, read y."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    p1x, p1y, p2x, p2y = points
    lo, hi, u = 0.0, 1.0, t
    for _ in range(60):
        est = _bezier(p1x, p2x, u)
        if abs(est - t) < 1e-9:
            break
        if est < t:
            lo = u
        else:
            hi = u
        u = (lo + hi) / 2.0
    return _bezier(p1y, p2y, u)


def spring_offset(spring, t):
    """Offset from the end value, for start 0 -> end 1 with zero velocity.

    The same three cases Flutter's _SpringSolution switches on.
    """
    m = spring["mass"]
    k = spring["stiffness"]
    c = spring["damping"]
    distance = -1.0  # start - end
    velocity = 0.0
    cmk = c * c - 4.0 * m * k
    if abs(cmk) < 1e-9:
        r = -c / (2.0 * m)
        c1 = distance
        c2 = velocity - r * distance
        return (c1 + c2 * t) * math.exp(r * t)
    if cmk > 0.0:
        q = math.sqrt(cmk)
        r1 = (-c - q) / (2.0 * m)
        r2 = (-c + q) / (2.0 * m)
        c2 = (velocity - r1 * distance) / (r2 - r1)
        c1 = distance - c2
        return c1 * math.exp(r1 * t) + c2 * math.exp(r2 * t)
    w = math.sqrt(4.0 * m * k - c * c) / (2.0 * m)
    r = c / (2.0 * m)
    c1 = distance
    c2 = (velocity + r * distance) / w
    return math.exp(-r * t) * (c1 * math.cos(w * t) + c2 * math.sin(w * t))


def spring_value(spring, t):
    return 1.0 + spring_offset(spring, t)


def spring_profile(spring, limit_ms=8000):
    """When the spring is done, and how far it overshoots on the way."""
    peak, peak_ms = 1.0, 0
    t_ms = 0
    settle = limit_ms
    while t_ms <= limit_ms:
        t = t_ms / 1000.0
        v = spring_value(spring, t)
        if v > peak:
            peak, peak_ms = v, t_ms
        velocity = (spring_value(spring, t + 0.0005) - v) / 0.0005
        if abs(v - 1.0) < SPRING_TOLERANCE and abs(velocity) < SPRING_TOLERANCE:
            settle = t_ms
            break
        t_ms += 1
    return {
        "settleMs": settle,
        "peak": peak,
        "peakMs": peak_ms,
        "overshootPct": round((peak - 1.0) * 100.0, 2),
    }


def spring_from_duration_bounce(duration_ms, bounce):
    """The spring a `spring(<ms>,<bounce>)` row describes, as mass/stiffness/damping.

    The bounce fixes the damping ratio (the overshoot it implies) and the
    duration fixes how long the motion takes to feel finished. The Dart keeps the
    catalogue's own constructor; this is only what the page solves so the bounce
    can be watched.
    """
    if bounce <= 0.0:
        ratio = 1.0
    else:
        ratio = 1.0 / math.sqrt(1.0 + (math.pi / math.log(1.0 / bounce)) ** 2)
    omega = 4.0 / (ratio * max(float(duration_ms), 1.0) / 1000.0)
    mass = 1.0
    return {"mass": mass, "stiffness": round(omega * omega * mass, 3),
            "damping": round(2.0 * ratio * omega * mass, 3)}


def load_catalogue(path=None):
    """The catalogue rows, read with the selector's own table parser.

    Same file, same parser, so a row the selector returns and a row the preview
    draws are the same row.
    """
    path = path or os.path.join(SKILL, "references", "catalogue.md")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return {}
    rows = {}
    for cells in _catalogue_table(text):
        row = dict(zip(_CATALOGUE_KEYS, cells))
        rows[row["id"]] = row
    return rows


_CATALOGUE_KEYS = ("id", "element", "event", "target", "d", "curve", "pkg", "cost", "tier",
                   "reduced", "not_for")


def _catalogue_table(text):
    if "## Rows" not in text:
        return []
    body = text.split("## Rows", 1)[1]
    for stop in ("## Implicit widget index", "## Coverage"):
        if stop in body:
            body = body.split(stop, 1)[0]
    out = []
    for line in body.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 11 or cells[0] in ("id", "") or set(cells[0]) <= set("- "):
            continue
        out.append(cells)
    return out


def row_motion(problems, path, row, mode, targets):
    """Resolve one catalogue row into the numbers the page will draw."""
    durations = [d.strip() for d in row["d"].split("/")]
    if len(durations) != 3:
        problems.add(path, "catalogue row %r has a malformed duration %r" % (row["id"], row["d"]))
        return None
    raw = durations[MODES.index(mode)]
    if raw == "-":
        problems.add(path, "row %r is not used in %s mode" % (row["id"], mode),
                     "pick another mode, or a row the catalogue uses in %s" % mode)
        return None
    if raw == "0":
        problems.add(path, "row %r changes state without animating in %s mode" % (row["id"], mode),
                     "there is nothing to watch; drop it from the preview")
        return None
    try:
        duration = int(raw)
    except ValueError:
        problems.add(path, "row %r has a non-numeric duration %r" % (row["id"], raw))
        return None
    curve_raw = row["curve"].strip()
    spring = re.match(r"spring\(\s*(\d+)\s*,\s*([0-9.]+)\s*\)", curve_raw)
    if spring:
        ms, bounce = int(spring.group(1)), float(spring.group(2))
        desc = spring_from_duration_bounce(ms, bounce)
        profile = spring_profile(desc)
        curve = {"kind": "spring", "spring": desc, "profile": profile,
                 "label": "spring(%d ms, bounce %g) · the page solves mass %g, stiffness %g, "
                          "damping %g" % (ms, bounce, desc["mass"], desc["stiffness"], desc["damping"]),
                 "dart": "SpringDescription.withDurationAndBounce(duration: Duration(milliseconds: %d), bounce: %g)"
                         % (ms, bounce)}
        duration = profile["settleMs"]
    elif curve_raw in CATALOGUE_CURVES:
        name = CATALOGUE_CURVES[curve_raw]
        points = NAMED_CURVES[name]
        curve = {"kind": "cubic", "name": name, "points": list(points),
                 "label": "%s · Curves.%s · Cubic(%s)"
                          % (curve_raw, name, ", ".join("%g" % p for p in points))}
    elif curve_raw in ("platform", "physics"):
        problems.add(path, "row %r uses %s, which is driven by the platform or by a gesture"
                     % (row["id"], curve_raw),
                     "draw it with an explicit curve and say so on the card, or pick a row with a curve")
        return None
    else:
        problems.add(path, "row %r has an unknown curve %r" % (row["id"], curve_raw))
        return None
    reduced = row["reduced"].strip()
    reduced_spec = {"duration": 0} if reduced == "instant" else (
        {"duration": 120} if reduced == "fade" else None)
    return {
        "duration": duration,
        "curve": curve,
        "reduced": reduced_spec,
        "row": row,
        "reduced_kind": reduced,
    }


def row_side_note(row):
    """What the page cannot draw, said on the card instead of left out."""
    target = row["target"].lower()
    notes = []
    if "haptic" in target:
        notes.append("The haptic on this row cannot be drawn: it fires on the device, not on the page.")
    if "sound" in target:
        notes.append("The sound on this row cannot be drawn: it plays on the device, not on the page.")
    if row["cost"] == "C":
        notes.append("Cost tier C: this one needs a device profile before it ships.")
    return " ".join(notes)


# ---------------------------------------------------------------- validation

class _Problems(list):
    def add(self, path, message, hint=None):
        text = "%s: %s" % (path, message)
        if hint:
            text += " (%s)" % hint
        self.append(text)

    def suggest(self, path, key, known):
        near = difflib.get_close_matches(key, list(known), n=1, cutoff=0.6)
        if near:
            self.add(path, "unknown key %r" % key, "did you mean %r?" % near[0])
        else:
            self.add(path, "unknown key %r" % key, "allowed: %s" % ", ".join(known))


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _num(problems, path, obj, key, lo=None, hi=None, required=True, default=None):
    if key not in obj or obj[key] is None:
        if required:
            problems.add(path, "missing %r" % key)
            return default
        return default
    v = obj[key]
    if not _is_number(v):
        problems.add("%s.%s" % (path, key), "must be a number, got %r" % (v,))
        return default
    if lo is not None and v < lo:
        problems.add("%s.%s" % (path, key), "must be >= %s, got %s" % (lo, v))
        return default
    if hi is not None and v > hi:
        problems.add("%s.%s" % (path, key), "must be <= %s, got %s" % (hi, v))
        return default
    return v


def _str(problems, path, obj, key, required=True, default=None, allow_empty=False):
    if key not in obj or obj[key] is None:
        if required:
            problems.add(path, "missing %r" % key)
        return default
    v = obj[key]
    if not isinstance(v, str):
        problems.add("%s.%s" % (path, key), "must be a string, got %r" % (v,))
        return default
    if not allow_empty and not v.strip():
        problems.add("%s.%s" % (path, key), "must not be empty")
        return default
    return v


def _is_hex(value):
    if not isinstance(value, str) or not value.startswith("#"):
        return False
    body = value[1:]
    return len(body) in (3, 4, 6, 8) and all(ch in "0123456789abcdefABCDEF" for ch in body)


def parse_curve(problems, path, raw):
    """A curve is a Flutter Curves name, a Cubic's four points, or a spring."""
    if isinstance(raw, str):
        if raw not in NAMED_CURVES:
            problems.add(
                path,
                "unknown curve %r" % raw,
                "known Flutter curves: %s; or pass {\"kind\": \"cubic\", \"points\": [x1, y1, x2, y2]}"
                % ", ".join(sorted(NAMED_CURVES)),
            )
            return None
        pts = NAMED_CURVES[raw]
        return {"kind": "cubic", "name": raw, "points": list(pts),
                "label": "%s · Cubic(%s)" % (raw, ", ".join("%g" % p for p in pts))}
    if not isinstance(raw, dict):
        problems.add(path, "must be a curve name, or an object with kind cubic/spring")
        return None
    for key in raw:
        if key not in ("kind", "name", "points", "mass", "stiffness", "damping"):
            problems.suggest(path, key, ("kind", "name", "points", "mass", "stiffness", "damping"))
    kind = raw.get("kind")
    if kind == "spring":
        spring = {
            "mass": _num(problems, path, raw, "mass", lo=0.0001),
            "stiffness": _num(problems, path, raw, "stiffness", lo=0.0001),
            "damping": _num(problems, path, raw, "damping", lo=0),
        }
        if any(v is None for v in spring.values()):
            return None
        profile = spring_profile(spring)
        label = "spring(%g, %g, %g) · settles %d ms, %s%% overshoot" % (
            spring["mass"], spring["stiffness"], spring["damping"],
            profile["settleMs"], ("%g" % profile["overshootPct"]),
        )
        return {"kind": "spring", "spring": spring, "profile": profile, "label": label}
    if kind == "cubic":
        points = raw.get("points")
        if not isinstance(points, list) or len(points) != 4:
            problems.add("%s.points" % path, "must be four numbers: [x1, y1, x2, y2]")
            return None
        if not all(_is_number(p) for p in points):
            problems.add("%s.points" % path, "every control point must be a number")
            return None
        x1, _, x2, _ = points
        if not (0.0 <= x1 <= 1.0 and 0.0 <= x2 <= 1.0):
            problems.add("%s.points" % path,
                         "x1 and x2 must be between 0 and 1 (got %g and %g)" % (x1, x2))
            return None
        name = raw.get("name") or "cubic"
        return {"kind": "cubic", "name": name, "points": [float(p) for p in points],
                "label": "%s · Cubic(%s)" % (name, ", ".join("%g" % p for p in points))}
    problems.add("%s.kind" % path, "must be \"cubic\" or \"spring\", got %r" % (kind,))
    return None


def _parse_state(problems, path, raw):
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        problems.add(path, "must be an object with any of opacity, y, x, scale")
        return {}
    out = {}
    for key in raw:
        if key not in ("opacity", "y", "x", "scale"):
            problems.suggest(path, key, ("opacity", "y", "x", "scale"))
            continue
        v = raw[key]
        if not _is_number(v):
            problems.add("%s.%s" % (path, key), "must be a number, got %r" % (v,))
            continue
        if key == "opacity" and not (0.0 <= v <= 1.0):
            problems.add("%s.opacity" % path, "must be between 0 and 1, got %s" % v)
            continue
        if key == "scale" and v <= 0:
            problems.add("%s.scale" % path, "must be greater than 0, got %s" % v)
            continue
        out[key] = float(v)
    return out


def _parse_motion(problems, path, raw, targets, row=None, mode="medium"):
    if not isinstance(raw, dict):
        problems.add(path, "missing the motion itself")
        return None
    for key in raw:
        if key not in MOTION_KEYS:
            problems.suggest(path, key, MOTION_KEYS)
    resolved = row_motion(problems, path, row, mode, targets) if row else None
    if raw.get("curve") is not None:
        curve = parse_curve(problems, "%s.curve" % path, raw.get("curve"))
    elif resolved:
        curve = resolved["curve"]
    else:
        problems.add("%s.curve" % path, "missing the curve")
        curve = None
    duration = _num(problems, path, raw, "duration", lo=0, hi=60000, required=False)
    if duration is None and resolved:
        duration = resolved["duration"]
    if duration is None and curve and curve["kind"] == "spring":
        duration = curve["profile"]["settleMs"]
    if duration is None:
        problems.add("%s.duration" % path, "missing the duration in milliseconds")
    stagger = _num(problems, path, raw, "stagger", lo=0, hi=2000, required=False, default=0)
    stagger_max = _num(problems, path, raw, "staggerMax", lo=1, hi=100, required=False,
                       default=max(1, len(targets)))
    hold = _num(problems, path, raw, "holdMs", lo=0, hi=20000, required=False, default=900)
    from_state = _parse_state(problems, "%s.from" % path, raw.get("from"))
    to_state = _parse_state(problems, "%s.to" % path, raw.get("to"))
    if not from_state and not to_state:
        problems.add(path, "needs from/to, e.g. {\"from\": {\"opacity\": 0, \"y\": 16}, "
                           "\"to\": {\"opacity\": 1, \"y\": 0}}")
    motion = {
        "row": row["id"] if row else None,
        "row_target": row["target"] if row else None,
        "row_cost": row["cost"] if row else None,
        "row_tier": row["tier"] if row else None,
        "reduced_kind": resolved["reduced_kind"] if resolved else None,
        "side_note": row_side_note(row) if row else "",
        "duration": duration,
        "curve": curve,
        "from": from_state,
        "to": to_state,
        "stagger": stagger,
        "staggerMax": stagger_max,
        "holdMs": hold,
    }
    if curve and duration is not None and curve["kind"] == "spring" and not row:
        settle = curve["profile"]["settleMs"]
        if abs(duration - settle) > max(40, settle * 0.1):
            motion["warnings"] = [
                "the spring settles at %d ms but the motion runs %d ms, so it is cut off; "
                "use %d ms or animateWith(SpringSimulation(...)) and let it finish"
                % (settle, duration, settle)
            ]
    return motion


def _parse_blocks(problems, blocks):
    if not isinstance(blocks, list) or not blocks:
        problems.add("screen.blocks", "needs at least one block to draw")
        return [], set()
    out, ids = [], {"screen"}
    for i, raw in enumerate(blocks):
        path = "screen.blocks[%d]" % i
        if not isinstance(raw, dict):
            problems.add(path, "must be an object with a \"kind\"")
            continue
        kind = raw.get("kind")
        if kind not in BLOCK_KINDS:
            problems.add("%s.kind" % path, "unknown block kind %r" % (kind,),
                         "allowed: %s" % ", ".join(BLOCK_KINDS))
            continue
        block = dict(raw)
        block_id = raw.get("id")
        if block_id is not None:
            if not isinstance(block_id, str) or not block_id.strip():
                problems.add("%s.id" % path, "must be a non-empty string")
            elif block_id in ids:
                problems.add("%s.id" % path, "duplicate block id %r" % block_id)
            else:
                ids.add(block_id)
        out.append(block)
    return out, ids


def load_spec(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except OSError as exc:
        raise SpecError(["%s: cannot read the spec (%s)" % (path, exc.strerror or exc)])
    except json.JSONDecodeError as exc:
        raise SpecError(["%s: not valid JSON at line %d column %d: %s"
                         % (path, exc.lineno, exc.colno, exc.msg)])
    return raw


def normalize(raw, catalogue=None):
    """Validate the spec and return it ready to render. Raises SpecError."""
    global CATALOGUE
    if catalogue is not None:
        CATALOGUE = catalogue
    elif not CATALOGUE:
        CATALOGUE = load_catalogue()
    problems = _Problems()
    if not isinstance(raw, dict):
        raise SpecError(["the spec must be a JSON object"])

    screen = raw.get("screen")
    if not isinstance(screen, dict):
        raise SpecError(["screen: missing - it holds the project's tokens and the frame"])

    tokens = screen.get("tokens")
    if not isinstance(tokens, dict):
        raise SpecError([
            "screen.tokens: missing - the preview draws with the project's own tokens, "
            "so read them from the theme first (references/preview.md)"
        ])

    colors_raw = tokens.get("colors")
    colors = {}
    if not isinstance(colors_raw, dict):
        problems.add("screen.tokens.colors", "missing - it needs %s" % ", ".join(COLORS))
    else:
        for key in COLORS:
            value = colors_raw.get(key)
            if value is None:
                problems.add("screen.tokens.colors.%s" % key,
                             "missing - every colour the frame draws with must come from the theme")
            elif not _is_hex(value):
                problems.add("screen.tokens.colors.%s" % key,
                             "must be a hex colour like #1A1A1A, got %r" % (value,))
            else:
                colors[key] = value
        for key in colors_raw:
            if key not in COLORS:
                problems.suggest("screen.tokens.colors", key, COLORS)

    typo = tokens.get("type")
    type_roles = {}
    family = None
    if not isinstance(typo, dict):
        problems.add("screen.tokens.type", "missing - it needs family and the four roles")
    else:
        family = _str(problems, "screen.tokens.type", typo, "family")
        for role in TYPE_ROLES:
            raw_role = typo.get(role)
            path = "screen.tokens.type.%s" % role
            if not isinstance(raw_role, dict):
                problems.add(path, "missing - needs size, weight and optionally height/tracking")
                continue
            role_out = {
                "size": _num(problems, path, raw_role, "size", lo=6, hi=200),
                "weight": _num(problems, path, raw_role, "weight", lo=100, hi=900,
                               required=False, default=400),
                "height": _num(problems, path, raw_role, "height", lo=0.5, hi=4,
                               required=False, default=1.3),
                "tracking": _num(problems, path, raw_role, "tracking", lo=-5, hi=10,
                                 required=False, default=0),
            }
            if role_out["size"] is not None:
                type_roles[role] = role_out

    radii_raw = tokens.get("radii")
    radii = {}
    if not isinstance(radii_raw, dict):
        problems.add("screen.tokens.radii", "missing - it needs card and button")
    else:
        for key in RADII:
            value = _num(problems, "screen.tokens.radii", radii_raw, key, lo=0, hi=400)
            if value is not None:
                radii[key] = value

    unit = tokens.get("unit")
    if unit is None:
        unit = 4
    elif not _is_number(unit) or not (1 <= unit <= 24):
        problems.add("screen.tokens.unit", "must be a number between 1 and 24")
        unit = 4

    frame_raw = screen.get("frame") or {}
    if not isinstance(frame_raw, dict):
        problems.add("screen.frame", "must be an object with width and height")
        frame_raw = {}
    frame = {
        "width": _num(problems, "screen.frame", frame_raw, "width", lo=200, hi=2000,
                      required=False, default=412),
        "height": _num(problems, "screen.frame", frame_raw, "height", lo=200, hi=2000,
                       required=False, default=915),
    }

    mode = screen.get("mode") or "medium"
    if mode not in MODES:
        problems.add("screen.mode", "must be one of %s" % ", ".join(MODES))

    blocks, block_ids = _parse_blocks(problems, screen.get("blocks"))

    proposals_raw = raw.get("proposals")
    proposals = []
    if not isinstance(proposals_raw, list) or not proposals_raw:
        problems.add("proposals", "needs at least one proposal to show")
        proposals_raw = []
    seen_ids = set()
    for i, prop in enumerate(proposals_raw):
        path = "proposals[%d]" % i
        if not isinstance(prop, dict):
            problems.add(path, "must be an object")
            continue
        for key in prop:
            if key not in PROPOSAL_KEYS:
                problems.suggest(path, key, PROPOSAL_KEYS)
        pid = _str(problems, path, prop, "id")
        if pid is not None:
            if not all(ch.isalnum() or ch in "-_" for ch in pid):
                problems.add("%s.id" % path, "use letters, digits, - and _ only, got %r" % pid)
            elif pid in seen_ids:
                problems.add("%s.id" % path, "duplicate proposal id %r" % pid)
            seen_ids.add(pid)
        name = _str(problems, path, prop, "name")
        prop_mode = prop.get("mode") or mode
        if prop_mode not in MODES:
            problems.add("%s.mode" % path, "must be one of %s" % ", ".join(MODES))

        targets = prop.get("targets")
        if not isinstance(targets, list) or not targets:
            problems.add("%s.targets" % path,
                         "name the blocks this motion moves, e.g. [\"row1\", \"row2\"]")
            targets = []
        else:
            clean = []
            for target in targets:
                if not isinstance(target, str):
                    problems.add("%s.targets" % path, "every target must be a block id string")
                elif target not in block_ids:
                    problems.add("%s.targets" % path,
                                 "%r is not a block id in screen.blocks" % target,
                                 "known ids: %s" % (", ".join(sorted(block_ids)) or "none"))
                elif target not in clean:
                    clean.append(target)
            targets = clean

        row = None
        if prop.get("row"):
            row_id = prop["row"]
            if not isinstance(row_id, str):
                problems.add("%s.row" % path, "must be a catalogue row id like \"list.stagger\"")
            elif row_id not in CATALOGUE:
                problems.add("%s.row" % path, "%r is not a row in references/catalogue.md" % row_id,
                             "run scripts/pick.py on the inventory and use the ids it returns")
            else:
                row = CATALOGUE[row_id]
        motion = _parse_motion(problems, "%s.motion" % path, prop.get("motion"), targets, row, prop_mode)
        exit_spec = None
        if prop.get("exit") is not None:
            raw_exit = prop["exit"]
            if not isinstance(raw_exit, dict):
                problems.add("%s.exit" % path, "must be an object with duration and curve")
            else:
                exit_curve = parse_curve(problems, "%s.exit.curve" % path, raw_exit.get("curve"))
                exit_duration = _num(problems, "%s.exit" % path, raw_exit, "duration",
                                     lo=0, hi=60000, required=False)
                if exit_duration is None and exit_curve and exit_curve["kind"] == "spring":
                    exit_duration = exit_curve["profile"]["settleMs"]
                if exit_duration is None:
                    problems.add("%s.exit.duration" % path, "missing the exit duration")
                exit_spec = {
                    "duration": exit_duration,
                    "curve": exit_curve,
                    "from": _parse_state(problems, "%s.exit.from" % path, raw_exit.get("from")),
                    "to": _parse_state(problems, "%s.exit.to" % path, raw_exit.get("to")),
                }

        reduced = prop.get("reduced")
        if reduced is not None:
            if not isinstance(reduced, dict):
                problems.add("%s.reduced" % path,
                             "must be an object like {\"duration\": 0} or {\"duration\": 120}")
            else:
                reduced = {"duration": _num(problems, "%s.reduced" % path, reduced, "duration",
                                            lo=0, hi=2000, required=False, default=0)}

        proposals.append({
            "id": pid,
            "name": name,
            "interaction": prop.get("interaction"),
            "mode": prop_mode,
            "why": prop.get("why"),
            "targets": targets,
            "motion": motion,
            "exit": exit_spec,
            "reduced": reduced,
        })

    if problems:
        raise SpecError(problems)

    title = raw.get("title") or ("%s - motion preview" % (screen.get("name") or "Screen"))
    summary = raw.get("summary")
    return {
        "title": title,
        "summary": summary,
        "screen": {
            "name": screen.get("name") or "Screen",
            "mode": mode,
            "surface": screen.get("surface") or "light",
            "tokens": {
                "colors": colors,
                "family": family,
                "type": type_roles,
                "radii": radii,
                "unit": unit,
            },
            "frame": frame,
            "blocks": blocks,
        },
        "proposals": proposals,
    }


# ---------------------------------------------------------------- numbers

def _px(v):
    return ("%g" % v) + " px"


def motion_numbers(prop):
    """The rows printed under the frame: exactly what the Dart code will hold."""
    motion = prop["motion"]
    rows = []
    if motion.get("row"):
        rows.append(("Row", "<b>%s</b> · %s · cost %s%s"
                     % (motion["row"], prop["mode"], motion.get("row_cost") or "?",
                        ", hero" if motion.get("row_tier") == "hero" else "")))
    if motion["curve"] and motion["curve"]["kind"] == "spring":
        spring = motion["curve"]["spring"]
        profile = motion["curve"]["profile"]
        rows.append(("Duration", "spring, settles in <b>%d ms</b>" % profile["settleMs"]))
        rows.append(("Curve", "SpringDescription(mass %g, stiffness %g, damping %g)"
                     % (spring["mass"], spring["stiffness"], spring["damping"])))
        rows.append(("Overshoot", "%s%% at %d ms"
                     % (("%g" % profile["overshootPct"]), profile["peakMs"])))
    else:
        rows.append(("Duration", "<b>%d ms</b>" % motion["duration"]))
        if motion["curve"]:
            rows.append(("Curve", motion["curve"]["label"]))
    from_state, to_state = motion["from"], motion["to"]
    dy = to_state.get("y", 0.0) - from_state.get("y", 0.0)
    dx = to_state.get("x", 0.0) - from_state.get("x", 0.0)
    if dy or dx:
        bits = []
        if dy:
            bits.append(_px(abs(dy)) + (" rise" if dy < 0 else " drop"))
        if dx:
            bits.append(_px(abs(dx)) + (" right" if dx > 0 else " left"))
        rows.append(("Travel", " + ".join(bits)))
    if "scale" in from_state or "scale" in to_state:
        rows.append(("Scale", "%g to %g" % (from_state.get("scale", 1.0),
                                            to_state.get("scale", 1.0))))
    if "opacity" in from_state or "opacity" in to_state:
        rows.append(("Opacity", "%g to %g" % (from_state.get("opacity", 1.0),
                                              to_state.get("opacity", 1.0))))
    moved = len(prop["targets"])
    if motion["stagger"]:
        steps = min(max(0, moved - 1), motion["staggerMax"] - 1)
        rows.append(("Stagger", "<b>%d ms</b> between items, max %d (%d items, %d ms spread)"
                     % (motion["stagger"], motion["staggerMax"], moved, steps * motion["stagger"])))
    elif moved == 1:
        rows.append(("Stagger", "none, one element"))
    else:
        rows.append(("Stagger", "none, all %d together" % moved))
    if prop["exit"]:
        curve = prop["exit"]["curve"]
        label = curve["label"] if curve else "same curve"
        rows.append(("Exit", "<b>%s ms</b> · %s" % (prop["exit"]["duration"], label)))
    enter_total = motion["duration"] + min(max(0, len(prop["targets"]) - 1),
                                           motion["staggerMax"] - 1) * motion["stagger"]
    rows.append(("Total", "%d ms%s" % (enter_total,
                                       ", plus the exit" if prop["exit"] else "")))
    return rows


def dart_snippet(prop):
    motion = prop["motion"]
    lines = ["// %s - %s" % (prop["id"], prop["mode"])]
    curve = motion["curve"]
    if curve and curve["kind"] == "spring" and curve.get("dart"):
        lines.append("const SpringDescription spring = %s;" % curve["dart"])
        lines.append("controller.animateWith(SpringSimulation(spring, 0, 1, 0));")
        lines.append("// the page solves the same spring: mass %g, stiffness %g, damping %g, %s%% overshoot"
                     % (curve["spring"]["mass"], curve["spring"]["stiffness"],
                        curve["spring"]["damping"], "%g" % curve["profile"]["overshootPct"]))
    elif curve and curve["kind"] == "spring":
        spring = curve["spring"]
        lines.append("const SpringDescription spring = SpringDescription(")
        lines.append("  mass: %g, stiffness: %g, damping: %g," % (
            spring["mass"], spring["stiffness"], spring["damping"]))
        lines.append(");")
        lines.append("controller.animateWith(SpringSimulation(spring, 0, 1, 0));")
        lines.append("// settles in %d ms, %s%% overshoot"
                     % (curve["profile"]["settleMs"], "%g" % curve["profile"]["overshootPct"]))
    else:
        lines.append("const Duration enter = Duration(milliseconds: %d);" % motion["duration"])
        if curve:
            if curve["name"] in NAMED_CURVES:
                lines.append("const Curve enterCurve = Curves.%s; // Cubic(%s)"
                             % (curve["name"], ", ".join("%g" % p for p in curve["points"])))
            else:
                lines.append("const Curve enterCurve = Cubic(%s);"
                             % ", ".join("%g" % p for p in curve["points"]))
    from_state, to_state = motion["from"], motion["to"]
    if from_state.get("y") or to_state.get("y"):
        lines.append("const double rise = %g; // Offset(0, %g) -> Offset.zero"
                     % (from_state.get("y", 0.0), from_state.get("y", 0.0)))
    if "scale" in from_state or "scale" in to_state:
        lines.append("const double scaleFrom = %g; // -> %g"
                     % (from_state.get("scale", 1.0), to_state.get("scale", 1.0)))
    if motion["stagger"]:
        lines.append("const Duration stagger = Duration(milliseconds: %d); // max %d items"
                     % (motion["stagger"], motion["staggerMax"]))
    if prop["exit"]:
        exit_curve = prop["exit"]["curve"]
        name = exit_curve["name"] if exit_curve else "easeInCubic"
        if name in NAMED_CURVES:
            lines.append("const Duration exit = Duration(milliseconds: %d); // Curves.%s"
                         % (prop["exit"]["duration"], name))
    lines.append("// gate: MediaQuery.maybeOf(context)?.disableAnimations ?? false")
    lines.append("//       -> jump to the end state, no movement")
    return "\n".join(lines)


# ---------------------------------------------------------------- blocks

def _e(value):
    return html.escape("" if value is None else str(value))


def _cls(kind, block):
    classes = ["b-" + kind]
    if block.get("grow"):
        classes.append("b-grow")
    return " ".join(classes)


def _data_mid(block):
    block_id = block.get("id")
    return ' data-mid="%s"' % _e(block_id) if block_id else ""


def render_block(block):
    kind = block["kind"]
    mid = _data_mid(block)
    if kind == "bar":
        trail = block.get("trailing")
        return ('<div class="%s"%s><span class="t-title">%s</span><span class="spacer"></span>'
                '<span class="t-label trail">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("title", "")), _e(trail or "")))
    if kind == "heading":
        return '<p class="%s t-display"%s>%s</p>' % (_cls(kind, block), mid,
                                                     _e(block.get("text", "")))
    if kind == "text":
        return '<p class="%s t-body"%s>%s</p>' % (_cls(kind, block), mid,
                                                  _e(block.get("text", "")))
    if kind == "metric":
        return ('<div class="%s"%s><span class="t-label cap">%s</span>'
                '<span class="t-display">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("label", "")),
                   _e(block.get("value", ""))))
    if kind == "card":
        rows = []
        for row in block.get("rows") or []:
            if isinstance(row, dict):
                rows.append('<div class="kv"><span class="t-body k">%s</span>'
                            '<span class="t-body">%s</span></div>'
                            % (_e(row.get("label", "")), _e(row.get("value", ""))))
        meta = block.get("meta")
        return ('<div class="%s"%s><div class="hd"><span class="t-title">%s</span>'
                '<span class="spacer"></span><span class="t-label meta">%s</span></div>%s</div>'
                % (_cls(kind, block), mid, _e(block.get("title", "")), _e(meta or ""),
                   "".join(rows)))
    if kind == "row":
        leading = ""
        if block.get("leading", "dot") == "dot":
            leading = '<span class="dot"></span>'
        meta = block.get("meta")
        value = block.get("value")
        return ('<div class="%s"%s>%s<div class="col"><span class="t-body">%s</span>'
                '<span class="t-label sub">%s</span></div>'
                '<span class="t-body val">%s</span></div>'
                % (_cls(kind, block), mid, leading, _e(block.get("title", "")),
                   _e(meta or ""), _e(value or "")))
    if kind == "chips":
        items = block.get("items") or []
        active = block.get("active", 0)
        chips = []
        for i, item in enumerate(items):
            chips.append('<span class="chip t-label%s">%s</span>'
                         % (" on" if i == active else "", _e(item)))
        return '<div class="%s"%s>%s</div>' % (_cls(kind, block), mid, "".join(chips))
    if kind == "field":
        return ('<div class="%s"%s><span class="t-label lab">%s</span>'
                '<span class="box t-body">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("label", "")),
                   _e(block.get("value", ""))))
    if kind == "button":
        variant = " ghost" if block.get("variant") == "ghost" else ""
        return '<div class="%s%s"%s>%s</div>' % (_cls(kind, block), variant, mid,
                                                 _e(block.get("label", "")))
    if kind == "image":
        play = '<span class="play"></span>' if block.get("video") else ""
        ratio = block.get("ratio", 1.6)
        return ('<div class="%s"%s style="aspect-ratio:%g">%s</div>'
                % (_cls(kind, block), mid, ratio, play))
    if kind == "logo":
        size = block.get("size", 96)
        return ('<div class="%s"%s style="width:%gpx;height:%gpx"><i></i><b></b></div>'
                % (_cls(kind, block), mid, size, size))
    if kind == "divider":
        return '<div class="%s"%s></div>' % (_cls(kind, block), mid)
    if kind == "space":
        if block.get("grow"):
            return '<div class="b-space b-grow"%s></div>' % mid
        size = block.get("size", 12)
        return '<div class="%s" style="height:%gpx"%s></div>' % (_cls(kind, block), size, mid)
    return ""


def frame_style(screen):
    tokens = screen["tokens"]
    colors = tokens["colors"]
    parts = [
        "--surface:%s" % colors["surface"],
        "--surface-alt:%s" % colors["surfaceAlt"],
        "--text:%s" % colors["text"],
        "--muted:%s" % colors["muted"],
        "--accent:%s" % colors["accent"],
        "--on-accent:%s" % colors["onAccent"],
        "--border:%s" % colors["border"],
        "--unit:%gpx" % tokens["unit"],
        "--r-card:%gpx" % tokens["radii"]["card"],
        "--r-button:%gpx" % tokens["radii"]["button"],
    ]
    for role, spec in tokens["type"].items():
        parts.append("--size-%s:%gpx" % (role, spec["size"]))
        parts.append("--w-%s:%g" % (role, spec["weight"]))
        parts.append("--lh-%s:%g" % (role, spec["height"]))
        parts.append("--tr-%s:%gpx" % (role, spec["tracking"]))
    return ";".join(parts)


def render_scene(screen):
    blocks = "".join(render_block(b) for b in screen["blocks"])
    return ('<div class="frame" style="%s">'
            '<div class="statusbar"><span>9:41</span>'
            '<span class="right"><i></i><i></i><i></i></span></div>'
            '<div class="screen" data-mid="screen">%s</div>'
            '<div class="homebar"></div></div>'
            % (frame_style(screen), blocks))


def render_card(index, prop, screen):
    rows = "".join("<dt>%s</dt><dd>%s</dd>" % (label, value)
                   for label, value in motion_numbers(prop))
    side = ""
    if (prop["motion"] or {}).get("side_note"):
        side = '<p class="side">%s</p>' % _e(prop["motion"]["side_note"])
    warnings = ""
    motion = prop["motion"]
    if motion and motion.get("warnings"):
        warnings = ('<p class="warn">%s</p>'
                    % "<br>".join(_e(w) for w in motion["warnings"]))
    why = '<p class="why">%s</p>' % _e(prop["why"]) if prop.get("why") else ""
    interaction = prop.get("interaction") or (prop["motion"] or {}).get("row") or prop["mode"]
    reduced_note = ("Reduced motion: the screen arrives in its final state with no movement, "
                    "so nothing here is lost when someone turns animation off.")
    if prop.get("reduced") and prop["reduced"]["duration"]:
        reduced_note = ("Reduced motion: one %d ms fade to the final state, no travel and no "
                        "scale." % prop["reduced"]["duration"])
    kind = (prop["motion"] or {}).get("reduced_kind")
    if kind == "fade":
        reduced_note = ("Reduced motion, as the catalogue says for this row: a fade only. "
                        "The 120 ms fade under this card is that fade.")
    elif kind == "none":
        reduced_note = ("Reduced motion: nothing changes for this row. The catalogue marks it safe "
                        "as it is: no travel, no flashing, nothing a user has to opt out of.")
    elif kind == "instant":
        reduced_note = ("Reduced motion, as the catalogue says for this row: instant. The change "
                        "lands in one frame with no movement.")
    return (
        '<section class="card" data-proposal="%s">'
        '<div class="card-head"><span class="idx">%02d</span>'
        '<span class="card-title">%s</span><span class="tag">%s</span></div>'
        '%s%s'
        '<div class="stage"><div class="slot">%s</div></div>'
        '<dl class="nums">%s</dl>%s'
        '<details class="dart"><summary>Dart, exactly these values</summary>'
        '<pre>%s</pre></details>'
        '<div class="controls">'
        '<button type="button" data-act="replay">Replay</button>'
        '<div class="seg" role="group" aria-label="Speed">'
        '<button type="button" data-speed="1" aria-pressed="true">1x</button>'
        '<button type="button" data-speed="0.5" aria-pressed="false">0.5x</button>'
        '<button type="button" data-speed="0.25" aria-pressed="false">0.25x</button>'
        '</div>'
        '<button type="button" class="toggle" data-act="reduced" aria-pressed="false">'
        'Reduced motion</button>'
        '</div>'
        '<p class="note">%s</p>'
        '</section>'
        % (_e(prop["id"]), index + 1, _e(prop["name"]), _e(interaction), why, side,
           render_scene(screen), rows, warnings, _e(dart_snippet(prop)), _e(reduced_note))
    )


def page_summary(spec):
    screen = spec["screen"]
    count = len(spec["proposals"])
    modes = sorted({p["mode"] for p in spec["proposals"]})
    if spec.get("summary"):
        return spec["summary"]
    return ("%s · %d × %d · %s · %d proposal%s. Each card loops one proposal; the numbers "
            "under a frame are the values that go into the Dart code."
            % (screen["name"], screen["frame"]["width"], screen["frame"]["height"],
               " / ".join(modes), count, "" if count == 1 else "s"))


def wire_curve(curve):
    """The curve as the page's JavaScript reads it: the same shape the spec uses."""
    if not curve:
        return None
    if curve["kind"] == "spring":
        spring = curve["spring"]
        return {"kind": "spring", "mass": spring["mass"],
                "stiffness": spring["stiffness"], "damping": spring["damping"]}
    return {"kind": "cubic", "name": curve["name"], "points": curve["points"]}


def render(spec, template=None):
    if template is None:
        with open(TEMPLATE, "r", encoding="utf-8") as fh:
            template = fh.read()
    screen = spec["screen"]
    colors = screen["tokens"]["colors"]
    swatches = "".join(
        '<span class="sw" style="background:%s" title="%s %s"></span>'
        % (colors[key], key, colors[key])
        for key in ("surface", "surfaceAlt", "accent", "text", "muted", "border")
    )
    cards = "".join(render_card(i, prop, screen) for i, prop in enumerate(spec["proposals"]))
    data = {
        "screen": screen["name"],
        "frame": screen["frame"],
        "proposals": [],
    }
    for prop in spec["proposals"]:
        motion = prop["motion"]
        exit_spec = None
        if prop["exit"]:
            exit_spec = {
                "duration": prop["exit"]["duration"],
                "curve": wire_curve(prop["exit"]["curve"]),
                "from": prop["exit"]["from"],
                "to": prop["exit"]["to"],
            }
        data["proposals"].append({
            "id": prop["id"],
            "name": prop["name"],
            "targets": prop["targets"],
            "motion": {
                "duration": motion["duration"],
                "curve": wire_curve(motion["curve"]),
                "from": motion["from"],
                "to": motion["to"],
                "stagger": motion["stagger"],
                "staggerMax": motion["staggerMax"],
                "holdMs": motion["holdMs"],
            },
            "exit": exit_spec,
            "reduced": prop["reduced"],
        })
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out = template
    for token, value in (
        ("@@TITLE@@", _e(spec["title"])),
        ("@@SUMMARY@@", _e(page_summary(spec))),
        ("@@SWATCHES@@", swatches),
        ("@@CARDS@@", cards),
        ("@@SPEC@@", payload),
        ("@@ACCENT@@", colors["accent"]),
        ("@@ACCENT_INK@@", colors["onAccent"]),
        ("@@FONT@@", '"%s", ui-sans-serif, system-ui, sans-serif' % screen["tokens"]["family"]),
        ("@@FRAME_W@@", "%g" % screen["frame"]["width"]),
        ("@@FRAME_H@@", "%g" % screen["frame"]["height"]),
    ):
        out = out.replace(token, value)
    return out


# ---------------------------------------------------------------- cli

def build(spec_path, out_path, open_after=False, quiet=False):
    spec = normalize(load_spec(spec_path))
    page = render(spec)
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    if not quiet:
        print("%s  (%d proposals, %d bytes, no external requests)"
              % (out_path, len(spec["proposals"]), len(page)))
        print("open it: %s" % os.path.abspath(out_path))
    if open_after:
        import webbrowser
        webbrowser.open("file://" + os.path.abspath(out_path))
    return spec, page


def check(spec_path):
    spec = normalize(load_spec(spec_path))
    screen = spec["screen"]
    print("%s  %d x %d  mode %s  %d blocks  %d proposals"
          % (spec["title"], screen["frame"]["width"], screen["frame"]["height"],
             screen["mode"], len(screen["blocks"]), len(spec["proposals"])))
    warnings = 0
    for i, prop in enumerate(spec["proposals"], 1):
        rows = dict(motion_numbers(prop))
        flat = " | ".join("%s: %s" % (k, v.replace("<b>", "").replace("</b>", ""))
                          for k, v in rows.items())
        print("\n%d. %s  (%s, %s)" % (i, prop["name"], prop["id"], prop["mode"]))
        print("   moves: %s" % ", ".join(prop["targets"]))
        print("   %s" % flat)
        for warn in (prop["motion"] or {}).get("warnings", []):
            warnings += 1
            print("   ! %s" % warn)
    print("\n%s" % ("all proposals are consistent" if not warnings
                    else "%d warning(s) above" % warnings))
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="motion_preview",
        description="Render proposed motion as one self-contained HTML page.")
    sub = parser.add_subparsers(dest="cmd")

    p_build = sub.add_parser("build", help="write the preview page")
    p_build.add_argument("spec", help="the JSON description of the proposals")
    p_build.add_argument("-o", "--out", default="motion-preview.html",
                         help="where to write the page (default: motion-preview.html)")
    p_build.add_argument("--open", action="store_true", help="open it in a browser")
    p_build.add_argument("--quiet", action="store_true")

    p_check = sub.add_parser("check", help="validate the spec and print what it will show")
    p_check.add_argument("spec", help="the JSON description of the proposals")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 0
    try:
        if args.cmd == "build":
            build(args.spec, args.out, open_after=args.open, quiet=args.quiet)
        else:
            check(args.spec)
    except SpecError as exc:
        sys.stderr.write("spec error:\n")
        for problem in exc.problems:
            sys.stderr.write("  %s\n" % problem)
        return EXIT_BAD_SPEC
    return 0


if __name__ == "__main__":
    sys.exit(main())
