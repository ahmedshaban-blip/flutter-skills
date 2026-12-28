"""One card, three paces: what each mode resolves to, so a card can switch.

A card carries its own mode, so the numbers under it and its Dart block have to
follow that mode without a rebuild. Each payload here is resolved from the
catalogue at build time, for every mode the row is used in, and written into the
page once. The page never invents a duration; it only chooses between the ones
this module resolved.
"""
import copy

from .catalogue import MODES, row_motion
from .fields import _Problems
from .numbers import dart_snippet, motion_numbers


def wire_curve(curve):
    """The curve as the page's JavaScript reads it: the same shape the spec uses."""
    if not curve:
        return None
    if curve["kind"] == "spring":
        spring = curve["spring"]
        return {"kind": "spring", "mass": spring["mass"],
                "stiffness": spring["stiffness"], "damping": spring["damping"]}
    return {"kind": "cubic", "name": curve["name"], "points": curve["points"]}


def _resolved(row, mode):
    problems = _Problems()
    resolved = row_motion(problems, "row", row, mode, ["screen"])
    return resolved, problems


def mode_payloads(prop):
    """Every mode the row is used in, as the page needs it. Unused modes say why."""
    out = {}
    row = (prop.get("motion") or {}).get("row_data")
    for mode in MODES:
        variant = copy.deepcopy(prop)
        variant["mode"] = mode
        if row:
            resolved, problems = _resolved(row, mode)
            if resolved is None:
                out[mode] = {"unavailable": problems[0] if problems else "not used in %s mode" % mode}
                continue
            variant["motion"]["duration"] = resolved["duration"]
            variant["motion"]["curve"] = resolved["curve"]
            variant["motion"]["reduced_kind"] = resolved["reduced_kind"]
        motion = variant["motion"]
        if not motion.get("duration"):
            out[mode] = {"unavailable": "no duration to draw in %s mode" % mode}
            continue
        out[mode] = {
            "duration": motion["duration"],
            "curve": wire_curve(motion["curve"]),
            "curveLabel": (motion["curve"] or {}).get("label", ""),
            "numbers": [[label, value] for label, value in motion_numbers(variant)],
            "dart": dart_snippet(variant),
        }
    return out
