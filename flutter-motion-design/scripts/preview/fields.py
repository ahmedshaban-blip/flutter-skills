"""Validation primitives: every problem names the field it is about."""
import difflib
from .curves import NAMED_CURVES, spring_profile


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


PROPOSAL_KEYS = (
    "id", "name", "row", "group", "order", "interaction", "mode", "why", "targets", "motion",
    "exit", "reduced",
)
