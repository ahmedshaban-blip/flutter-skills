"""The page around the cards: groups, the summary panel, and the payload."""
import json

from .modes import mode_payloads, wire_curve
from .paths import CSS, JS, TEMPLATE
from .render_blocks import _e
from .render_card import render_card


def group_cards(spec):
    """Cards in the order the spec asked for, grouped by the area they belong to."""
    order, names = [], {}
    for index, prop in enumerate(spec["proposals"]):
        name = prop.get("group") or "Proposals"
        if name not in names:
            names[name] = {"name": name, "order": prop.get("order", index), "props": []}
            order.append(name)
        names[name]["props"].append((index, prop))
    groups = [names[n] for n in order]
    groups.sort(key=lambda g: (g["order"], g["name"]))
    return groups


def with_modes(spec):
    """Resolve every mode of every card once, before anything reads them.

    Both the card markup and the page's payload read the same resolved modes, so
    a card's mode buttons and the geometry the page animates cannot disagree.
    """
    for prop in spec["proposals"]:
        if not prop.get("modes"):
            prop["modes"] = mode_payloads(prop)
    return spec


def render_groups(spec, screen):
    out = []
    for group in group_cards(spec):
        cards = "".join(render_card(index, prop, screen) for index, prop in group["props"])
        out.append(
            '<section class="group" data-group="%s" data-cards="%d">'
            '<div class="group-head">'
            '<label class="pick"><input type="checkbox" data-group-check aria-label="Choose this group">'
            '<span class="group-name">%s</span></label>'
            '<span class="count" data-group-count><b>0</b> / %d chosen</span>'
            '</div><div class="grid">%s</div></section>'
            % (_e(group["name"]), len(group["props"]), _e(group["name"]), len(group["props"]), cards))
    return "".join(out)


def page_summary(spec):
    if spec.get("summary"):
        return spec["summary"]
    screen = spec["screen"]
    count = len(spec["proposals"])
    groups = len(group_cards(spec))
    return ("%s · %d × %d · %d proposal%s in %d group%s. Each card carries its own pace, so two "
            "cards can be compared across modes; tick what you want and copy the list back."
            % (screen["name"], screen["frame"]["width"], screen["frame"]["height"],
               count, "" if count == 1 else "s", groups, "" if groups == 1 else "s"))


def _payload(spec):
    screen = spec["screen"]
    data = {
        "screen": screen["name"],
        "theme": screen.get("surface") or "light",
        "defaultMode": screen["mode"],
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
            "row": (motion or {}).get("row") or "",
            "group": prop.get("group") or "Proposals",
            "mode": prop["mode"],
            "targets": prop["targets"],
            "modes": prop["modes"],
            "motion": {
                "from": motion["from"],
                "to": motion["to"],
                "stagger": motion["stagger"],
                "staggerMax": motion["staggerMax"],
                "holdMs": motion["holdMs"],
            },
            "exit": exit_spec,
            "reduced": prop["reduced"],
        })
    return data


def render(spec, template=None, css=None, js=None):
    if template is None:
        with open(TEMPLATE, "r", encoding="utf-8") as fh:
            template = fh.read()
    if css is None:
        with open(CSS, "r", encoding="utf-8") as fh:
            css = fh.read()
    if js is None:
        with open(JS, "r", encoding="utf-8") as fh:
            js = fh.read()
    screen = spec["screen"]
    with_modes(spec)
    colors = screen["tokens"]["colors"]
    swatches = "".join(
        '<span class="sw" style="background:%s" title="%s %s"></span>'
        % (colors[key], key, colors[key])
        for key in ("surface", "surfaceAlt", "accent", "text", "muted", "border")
    )
    payload = json.dumps(_payload(spec), separators=(",", ":")).replace("</", "<\\/")
    out = template
    for token, value in (
        ("@@CSS@@", css),
        ("@@JS@@", js),
        ("@@TITLE@@", _e(spec["title"])),
        ("@@SUMMARY@@", _e(page_summary(spec))),
        ("@@SWATCHES@@", swatches),
        ("@@CARDS@@", render_groups(spec, screen)),
        ("@@SPEC@@", payload),
        ("@@ACCENT@@", colors["accent"]),
        ("@@ACCENT_INK@@", colors["onAccent"]),
        ("@@FONT@@", '"%s", ui-sans-serif, system-ui, sans-serif' % screen["tokens"]["family"]),
        ("@@FRAME_W@@", "%g" % screen["frame"]["width"]),
        ("@@FRAME_H@@", "%g" % screen["frame"]["height"]),
    ):
        out = out.replace(token, value)
    return out
