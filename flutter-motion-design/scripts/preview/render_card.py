"""One proposal as a card: the frame, its numbers, its Dart, and its own mode."""
from .modes import mode_payloads
from .numbers import dart_snippet, motion_numbers
from .render_blocks import _e, render_scene

MODES = ("calm", "medium", "bold")


def _reduced_note(prop):
    note = ("Reduced motion: the screen arrives in its final state with no movement, "
            "so nothing here is lost when someone turns animation off.")
    if prop.get("reduced") and prop["reduced"]["duration"]:
        note = ("Reduced motion: one %d ms fade to the final state, no travel and no "
                "scale." % prop["reduced"]["duration"])
    kind = (prop["motion"] or {}).get("reduced_kind")
    if kind == "fade":
        if prop.get("reduced") and prop["reduced"]["duration"]:
            note = ("Reduced motion, as the catalogue says for this row: a fade only, no travel. "
                    "The %d ms fade under this card is that fade."
                    % prop["reduced"]["duration"])
        else:
            note = ("Reduced motion, as the catalogue says for this row: a fade only, no travel, "
                    "no scale. With no reduced duration in the spec this card lands in its final "
                    "state at once; give it reduced.duration to preview the fade itself.")
    elif kind == "none":
        note = ("Reduced motion: nothing changes for this row. The catalogue marks it safe as it "
                "is: no travel, no flashing, nothing a user has to opt out of.")
    elif kind == "instant":
        note = ("Reduced motion, as the catalogue says for this row: instant. The change lands "
                "in one frame with no movement.")
    return note


def _mode_buttons(prop):
    payloads = prop.get("modes") or mode_payloads(prop)
    buttons = []
    for mode in MODES:
        payload = payloads.get(mode)
        off = "" if payload and not payload.get("unavailable") else " disabled"
        pressed = "true" if mode == prop["mode"] else "false"
        title = "" if not off else ' title="%s"' % _e(payload.get("unavailable", "") if payload else "")
        buttons.append('<button type="button" data-mode="%s" aria-pressed="%s"%s%s>%s</button>'
                       % (mode, pressed, off, title, mode.capitalize()))
    return "".join(buttons)


def render_card(index, prop, screen):
    rows = "".join("<dt>%s</dt><dd>%s</dd>" % (label, value)
                   for label, value in motion_numbers(prop))
    side = ""
    if (prop["motion"] or {}).get("side_note"):
        side = '<p class="side">%s</p>' % _e(prop["motion"]["side_note"])
    warnings = ""
    if (prop["motion"] or {}).get("warnings"):
        warnings = ('<p class="warn">%s</p>'
                    % "<br>".join(_e(w) for w in prop["motion"]["warnings"]))
    why = '<p class="why">%s</p>' % _e(prop["why"]) if prop.get("why") else ""
    tag = prop.get("interaction") or (prop["motion"] or {}).get("row") or prop["mode"]
    return (
        '<article class="card" data-proposal="%s" data-mode="%s">'
        '<div class="card-head">'
        '<label class="pick"><input type="checkbox" data-card-check aria-label="Choose this motion">'
        '<span class="idx">%02d</span></label>'
        '<span class="card-title">%s</span><span class="tag">%s</span></div>'
        '%s%s'
        '<div class="stage"><div class="slot">%s</div></div>'
        '<dl class="nums" data-nums>%s</dl>%s'
        '<details class="dart"><summary>Dart, exactly these values</summary>'
        '<pre data-dart>%s</pre></details>'
        '<div class="controls">'
        '<div class="seg" role="group" aria-label="This card\'s pace">%s</div>'
        '<span class="mode-note" data-mode-note></span>'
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
        '</article>'
        % (_e(prop["id"]), _e(prop["mode"]), index + 1, _e(prop["name"]), _e(tag), why, side,
           render_scene(screen), rows, warnings, _e(dart_snippet(prop)),
           _mode_buttons(prop), _e(_reduced_note(prop)))
    )
