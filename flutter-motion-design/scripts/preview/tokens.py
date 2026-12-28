"""The project's colours, type, radii and frame, validated."""
from .catalogue import MODES
from .errors import SpecError
from .fields import _Problems, _is_hex, _is_number, _num, _str
from .spec_blocks import _parse_blocks


COLORS = ("surface", "surfaceAlt", "text", "muted", "accent", "onAccent", "border")
TYPE_ROLES = ("display", "title", "body", "label")
RADII = ("card", "button")


def parse_tokens(raw):
    """Validate the tokens, the frame and the blocks; collect every problem.

    Returns the problems so far plus what the proposal pass needs. Raises
    SpecError when the spec has no screen or no tokens at all."""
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



    return problems, {
        "screen": screen,
        "colors": colors,
        "family": family,
        "type_roles": type_roles,
        "radii": radii,
        "unit": unit,
        "frame": frame,
        "mode": mode,
        "blocks": blocks,
        "block_ids": block_ids,
    }
