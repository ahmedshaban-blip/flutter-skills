"""The frame: the proposed shapes, drawn."""
import html


def _e(value):
    return html.escape("" if value is None else str(value))


def _cls(kind, block):
    classes = ["b-" + kind]
    if block.get("grow"):
        classes.append("b-grow")
    return " ".join(classes)


def _data_mid(block):
    block_id = block.get("id")
    return ' data-mid="%s"' % _e(block_id) if block_id else ""


def render_block(block):
    kind = block["kind"]
    mid = _data_mid(block)
    if kind == "bar":
        trail = block.get("trailing")
        return ('<div class="%s"%s><span class="t-title">%s</span><span class="spacer"></span>'
                '<span class="t-label trail">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("title", "")), _e(trail or "")))
    if kind == "heading":
        return '<p class="%s t-display"%s>%s</p>' % (_cls(kind, block), mid,
                                                     _e(block.get("text", "")))
    if kind == "text":
        return '<p class="%s t-body"%s>%s</p>' % (_cls(kind, block), mid,
                                                  _e(block.get("text", "")))
    if kind == "metric":
        return ('<div class="%s"%s><span class="t-label cap">%s</span>'
                '<span class="t-display">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("label", "")),
                   _e(block.get("value", ""))))
    if kind == "card":
        rows = []
        for row in block.get("rows") or []:
            if isinstance(row, dict):
                rows.append('<div class="kv"><span class="t-body k">%s</span>'
                            '<span class="t-body">%s</span></div>'
                            % (_e(row.get("label", "")), _e(row.get("value", ""))))
        meta = block.get("meta")
        return ('<div class="%s"%s><div class="hd"><span class="t-title">%s</span>'
                '<span class="spacer"></span><span class="t-label meta">%s</span></div>%s</div>'
                % (_cls(kind, block), mid, _e(block.get("title", "")), _e(meta or ""),
                   "".join(rows)))
    if kind == "row":
        leading = ""
        if block.get("leading", "dot") == "dot":
            leading = '<span class="dot"></span>'
        meta = block.get("meta")
        value = block.get("value")
        return ('<div class="%s"%s>%s<div class="col"><span class="t-body">%s</span>'
                '<span class="t-label sub">%s</span></div>'
                '<span class="t-body val">%s</span></div>'
                % (_cls(kind, block), mid, leading, _e(block.get("title", "")),
                   _e(meta or ""), _e(value or "")))
    if kind == "chips":
        items = block.get("items") or []
        active = block.get("active", 0)
        chips = []
        for i, item in enumerate(items):
            chips.append('<span class="chip t-label%s">%s</span>'
                         % (" on" if i == active else "", _e(item)))
        return '<div class="%s"%s>%s</div>' % (_cls(kind, block), mid, "".join(chips))
    if kind == "field":
        return ('<div class="%s"%s><span class="t-label lab">%s</span>'
                '<span class="box t-body">%s</span></div>'
                % (_cls(kind, block), mid, _e(block.get("label", "")),
                   _e(block.get("value", ""))))
    if kind == "button":
        variant = " ghost" if block.get("variant") == "ghost" else ""
        return '<div class="%s%s"%s>%s</div>' % (_cls(kind, block), variant, mid,
                                                 _e(block.get("label", "")))
    if kind == "image":
        play = '<span class="play"></span>' if block.get("video") else ""
        ratio = block.get("ratio", 1.6)
        return ('<div class="%s"%s style="aspect-ratio:%g">%s</div>'
                % (_cls(kind, block), mid, ratio, play))
    if kind == "logo":
        size = block.get("size", 96)
        return ('<div class="%s"%s style="width:%gpx;height:%gpx"><i></i><b></b></div>'
                % (_cls(kind, block), mid, size, size))
    if kind == "divider":
        return '<div class="%s"%s></div>' % (_cls(kind, block), mid)
    if kind == "space":
        if block.get("grow"):
            return '<div class="b-space b-grow"%s></div>' % mid
        size = block.get("size", 12)
        return '<div class="%s" style="height:%gpx"%s></div>' % (_cls(kind, block), size, mid)
    return ""


def frame_style(screen):
    tokens = screen["tokens"]
    colors = tokens["colors"]
    parts = [
        "--surface:%s" % colors["surface"],
        "--surface-alt:%s" % colors["surfaceAlt"],
        "--text:%s" % colors["text"],
        "--muted:%s" % colors["muted"],
        "--accent:%s" % colors["accent"],
        "--on-accent:%s" % colors["onAccent"],
        "--border:%s" % colors["border"],
        "--unit:%gpx" % tokens["unit"],
        "--r-card:%gpx" % tokens["radii"]["card"],
        "--r-button:%gpx" % tokens["radii"]["button"],
    ]
    for role, spec in tokens["type"].items():
        parts.append("--size-%s:%gpx" % (role, spec["size"]))
        parts.append("--w-%s:%g" % (role, spec["weight"]))
        parts.append("--lh-%s:%g" % (role, spec["height"]))
        parts.append("--tr-%s:%gpx" % (role, spec["tracking"]))
    return ";".join(parts)


def render_scene(screen):
    blocks = "".join(render_block(b) for b in screen["blocks"])
    return ('<div class="frame" style="%s">'
            '<div class="statusbar"><span>9:41</span>'
            '<span class="right"><i></i><i></i><i></i></span></div>'
            '<div class="screen" data-mid="screen">%s</div>'
            '<div class="homebar"></div></div>'
            % (frame_style(screen), blocks))
