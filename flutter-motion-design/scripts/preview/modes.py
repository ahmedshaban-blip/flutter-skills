"""One card, three paces: what each mode resolves to, so a card can switch.

A card carries its own mode, so the numbers under it and its Dart block have to
follow that mode without a rebuild. Each payload here is resolved from the
catalogue at build time, for every mode the row is used in, and written into the
page once. The page never invents a duration; it only chooses between the ones
this module resolved.

A mode is a pace, not a clock, so the payload carries the geometry as well: the
travel, the scale, the stagger and the exit, rescaled from the mode the spec was
written in by mode_geometry. The page animates from that payload, which is what
makes a Bold card move like Bold and not only run Medium longer.
"""
import copy

from .catalogue import MODES, row_motion
from .fields import _Problems
from .mode_geometry import apply as apply_mode_geometry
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


def _reason(problems, mode):
    """Why a mode is not drawn, without the "row:" field path in front of it."""
    text = problems[0] if problems else ""
    if text.startswith("row: "):
        text = text[len("row: "):]
    return text or "not used in %s mode" % mode


def _exit_payload(exit_spec):
    if not exit_spec:
        return None
    return {"duration": exit_spec["duration"], "curve": wire_curve(exit_spec["curve"]),
            "from": exit_spec.get("from") or {}, "to": exit_spec.get("to") or {}}


def _geometry(motion):
    return {"from": motion["from"], "to": motion["to"], "stagger": motion["stagger"],
            "staggerMax": motion["staggerMax"], "holdMs": motion["holdMs"]}


def mode_payloads(prop):
    """Every mode the row is used in, as the page needs it. Unused modes say why."""
    out = {}
    row = (prop.get("motion") or {}).get("row_data")
    base_mode = prop["mode"]
    for mode in MODES:
        variant = copy.deepcopy(prop)
        variant["mode"] = mode
        if row:
            resolved, problems = _resolved(row, mode)
            if resolved is None:
                out[mode] = {"unavailable": _reason(problems, mode)}
                continue
            variant["motion"]["duration"] = resolved["duration"]
            variant["motion"]["curve"] = resolved["curve"]
            variant["motion"]["reduced_kind"] = resolved["reduced_kind"]
        motion = variant["motion"]
        if not motion.get("duration"):
            out[mode] = {"unavailable": "no duration to draw in %s mode" % mode}
            continue
        apply_mode_geometry(variant, base_mode, mode)
        motion = variant["motion"]
        out[mode] = {
            "duration": motion["duration"],
            "curve": wire_curve(motion["curve"]),
            "curveLabel": (motion["curve"] or {}).get("label", ""),
            "motion": _geometry(motion),
            "exit": _exit_payload(variant["exit"]),
            "numbers": [[label, value] for label, value in motion_numbers(variant)],
            "dart": dart_snippet(variant),
        }
    return out
