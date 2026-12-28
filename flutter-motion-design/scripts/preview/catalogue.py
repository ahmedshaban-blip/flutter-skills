"""Reading the catalogue and turning one row into the numbers the page draws."""
import math
import os
import re
from .curves import NAMED_CURVES, spring_profile
from .paths import SKILL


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
