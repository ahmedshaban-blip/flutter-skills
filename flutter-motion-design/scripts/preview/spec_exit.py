"""The way out: what a proposal does when it leaves, if it leaves at all."""
from .fields import _num, _parse_state, parse_curve


def parse_exit(problems, path, prop):
    """The exit half of a proposal, or None when it only ever enters."""
    raw = prop.get("exit")
    if raw is None:
        return None
    if not isinstance(raw, dict):
        problems.add("%s.exit" % path, "must be an object with duration and curve")
        return None
    curve = parse_curve(problems, "%s.exit.curve" % path, raw.get("curve"))
    duration = _num(problems, "%s.exit" % path, raw, "duration", lo=0, hi=60000, required=False)
    if duration is None and curve and curve["kind"] == "spring":
        duration = curve["profile"]["settleMs"]
    if duration is None:
        problems.add("%s.exit.duration" % path, "missing the exit duration")
    return {
        "duration": duration,
        "curve": curve,
        "from": _parse_state(problems, "%s.exit.from" % path, raw.get("from")),
        "to": _parse_state(problems, "%s.exit.to" % path, raw.get("to")),
    }
