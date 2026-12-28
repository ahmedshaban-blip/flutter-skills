"""One proposal's motion."""

from . import state
from .catalogue import row_motion
from .notes import row_side_note
from .fields import _num, _parse_state, parse_curve


MOTION_KEYS = ("duration", "curve", "from", "to", "stagger", "staggerMax", "holdMs")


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
        "row_data": row,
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
