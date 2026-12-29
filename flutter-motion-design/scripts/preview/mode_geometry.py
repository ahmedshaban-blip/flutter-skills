"""Policy's mode table, and one proposal's geometry in another mode.

A mode is a pace, not a clock. Switching a card from medium to bold has to move
it further, stagger it harder and land a bigger scale change, not only run the
same motion for longer. The numbers live in `references/policy.md`, the file
that wins when two files disagree, so this module reads that table instead of
restating it here.

The spec is authored in the card's own mode. For another mode every mode-driven
number is scaled by the ratio between the two modes in policy's table: travel,
scale-from, stagger and the exit duration. A number the spec chose for its own
geometry (a sheet's 240 px, a splash's 220 ms staging) keeps its shape and moves
with the pace instead of being replaced by a flat policy value, and policy's own
value is the cap it may not cross.
"""
import os

from .paths import SKILL


COLUMNS = ("mode", "feel", "enter", "exit", "move", "travel", "scale", "stagger",
           "staggerMax", "overshoot", "zoom", "parallax", "hero")

# The columns this module reads, under the names the rest of the engine uses.
KEYS = ("enter", "exit", "travel", "scale", "stagger", "staggerMax")


def _rows(text):
    """The modes table, read the way catalogue.py reads the catalogue."""
    if "## Modes" not in text:
        return {}
    body = text.split("## Modes", 1)[1]
    for stop in ("\n## ", "\n# "):
        if stop in body:
            body = body.split(stop, 1)[0]
    rows = {}
    for line in body.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != len(COLUMNS) or cells[0] in ("mode", ""):
            continue
        if set(cells[0]) <= set("- "):
            continue
        rows[cells[0]] = dict(zip(COLUMNS, cells))
    return rows


def load_policy(path=None):
    path = path or os.path.join(SKILL, "references", "policy.md")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return _rows(fh.read())
    except OSError:
        return {}


MODE_TABLE = load_policy()


def numbers(mode):
    """One mode's pace as numbers, or None when policy has no usable row."""
    row = MODE_TABLE.get(mode)
    if not row:
        return None
    out = {}
    for key in KEYS:
        try:
            out[key] = float(row[key])
        except (KeyError, ValueError):
            return None
    out["staggerMax"] = int(out["staggerMax"])
    return out


def _round(value):
    return round(value, 2)


def apply(prop, base_mode, mode):
    """Scale one proposal's copy from the mode it was written in to `mode`."""
    base, want = numbers(base_mode), numbers(mode)
    motion = prop.get("motion") or {}
    if not base or not want or base_mode == mode or not motion:
        return prop
    _travel(motion, base, want)
    _scale(motion, base, want)
    _stagger(motion, base, want)
    _exit(prop, base, want)
    return prop


def _travel(motion, base, want):
    if not base["travel"]:
        return
    factor = want["travel"] / base["travel"]
    for side in ("from", "to"):
        state = motion.get(side) or {}
        for axis in ("x", "y"):
            if axis in state:
                state[axis] = _round(float(state[axis]) * factor)


def _scale(motion, base, want):
    cap = abs(1.0 - want["scale"])
    base_gap = 1.0 - base["scale"]
    for side in ("from", "to"):
        state = motion.get(side) or {}
        if "scale" not in state:
            continue
        gap = 1.0 - float(state["scale"])
        if base_gap:
            gap = gap * (1.0 - want["scale"]) / base_gap
        if abs(gap) > cap:
            gap = cap if gap > 0 else -cap
        state["scale"] = _round(1.0 - gap)


def _stagger(motion, base, want):
    stagger = float(motion.get("stagger") or 0)
    if not stagger or not base["stagger"]:
        return
    motion["stagger"] = int(round(stagger * want["stagger"] / base["stagger"]))
    motion["staggerMax"] = max(1, min(int(motion.get("staggerMax") or 1), want["staggerMax"]))


def _exit(prop, base, want):
    exit_spec = prop.get("exit")
    if not exit_spec or not exit_spec.get("duration") or not base["exit"]:
        return
    exit_spec["duration"] = int(round(exit_spec["duration"] * want["exit"] / base["exit"]))
