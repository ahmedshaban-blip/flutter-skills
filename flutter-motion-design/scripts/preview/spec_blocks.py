"""The frame's blocks, and the JSON file."""
import json
from .errors import SpecError


BLOCK_KINDS = (
    "bar", "heading", "text", "metric", "card", "row", "chips",
    "field", "button", "divider", "space", "image", "logo",
)


def _parse_blocks(problems, blocks):
    if not isinstance(blocks, list) or not blocks:
        problems.add("screen.blocks", "needs at least one block to draw")
        return [], set()
    out, ids = [], {"screen"}
    for i, raw in enumerate(blocks):
        path = "screen.blocks[%d]" % i
        if not isinstance(raw, dict):
            problems.add(path, "must be an object with a \"kind\"")
            continue
        kind = raw.get("kind")
        if kind not in BLOCK_KINDS:
            problems.add("%s.kind" % path, "unknown block kind %r" % (kind,),
                         "allowed: %s" % ", ".join(BLOCK_KINDS))
            continue
        block = dict(raw)
        block_id = raw.get("id")
        if block_id is not None:
            if not isinstance(block_id, str) or not block_id.strip():
                problems.add("%s.id" % path, "must be a non-empty string")
            elif block_id in ids:
                problems.add("%s.id" % path, "duplicate block id %r" % block_id)
            else:
                ids.add(block_id)
        out.append(block)
    return out, ids


def load_spec(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except OSError as exc:
        raise SpecError(["%s: cannot read the spec (%s)" % (path, exc.strerror or exc)])
    except json.JSONDecodeError as exc:
        raise SpecError(["%s: not valid JSON at line %d column %d: %s"
                         % (path, exc.lineno, exc.colno, exc.msg)])
    return raw
