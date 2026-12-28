"""The page around the frames."""
import json
from .numbers import dart_snippet, motion_numbers
from .paths import TEMPLATE
from .render_blocks import _e, render_scene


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
