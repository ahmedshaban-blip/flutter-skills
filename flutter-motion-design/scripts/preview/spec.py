"""Validate a whole spec."""
from .catalogue import MODES, load_catalogue
from .errors import SpecError
from .fields import PROPOSAL_KEYS, _num, _str
from .groups import group_of, order_of
from .spec_exit import parse_exit
from .spec_motion import _parse_motion
from . import state
from .tokens import parse_tokens


def normalize(raw, catalogue=None):
    """Validate the spec and return it ready to render. Raises SpecError."""
    if catalogue is not None:
        state.CATALOGUE = catalogue
    elif not state.CATALOGUE:
        state.CATALOGUE = load_catalogue()
    problems, ctx = parse_tokens(raw)
    screen = ctx["screen"]
    mode = ctx["mode"]
    blocks = ctx["blocks"]
    block_ids = ctx["block_ids"]
    colors = ctx["colors"]
    family = ctx["family"]
    type_roles = ctx["type_roles"]
    radii = ctx["radii"]
    unit = ctx["unit"]
    frame = ctx["frame"]
    proposals = []
    proposals_raw = raw.get("proposals")
    proposals = []
    if not isinstance(proposals_raw, list) or not proposals_raw:
        problems.add("proposals", "needs at least one proposal to show")
        proposals_raw = []
    seen_ids = set()
    for i, prop in enumerate(proposals_raw):
        path = "proposals[%d]" % i
        if not isinstance(prop, dict):
            problems.add(path, "must be an object")
            continue
        for key in prop:
            if key not in PROPOSAL_KEYS:
                problems.suggest(path, key, PROPOSAL_KEYS)
        pid = _str(problems, path, prop, "id")
        if pid is not None:
            if not all(ch.isalnum() or ch in "-_" for ch in pid):
                problems.add("%s.id" % path, "use letters, digits, - and _ only, got %r" % pid)
            elif pid in seen_ids:
                problems.add("%s.id" % path, "duplicate proposal id %r" % pid)
            seen_ids.add(pid)
        name = _str(problems, path, prop, "name")
        group = group_of(problems, path, prop)
        order = order_of(problems, path, prop, i)
        prop_mode = prop.get("mode") or mode
        if prop_mode not in MODES:
            problems.add("%s.mode" % path, "must be one of %s" % ", ".join(MODES))

        targets = prop.get("targets")
        if not isinstance(targets, list) or not targets:
            problems.add("%s.targets" % path,
                         "name the blocks this motion moves, e.g. [\"row1\", \"row2\"]")
            targets = []
        else:
            clean = []
            for target in targets:
                if not isinstance(target, str):
                    problems.add("%s.targets" % path, "every target must be a block id string")
                elif target not in block_ids:
                    problems.add("%s.targets" % path,
                                 "%r is not a block id in screen.blocks" % target,
                                 "known ids: %s" % (", ".join(sorted(block_ids)) or "none"))
                elif target not in clean:
                    clean.append(target)
            targets = clean

        row = None
        if prop.get("row"):
            row_id = prop["row"]
            if not isinstance(row_id, str):
                problems.add("%s.row" % path, "must be a catalogue row id like \"list.stagger\"")
            elif row_id not in state.CATALOGUE:
                problems.add("%s.row" % path, "%r is not a row in references/catalogue.md" % row_id,
                             "run scripts/pick.py on the inventory and use the ids it returns")
            else:
                row = state.CATALOGUE[row_id]
        motion = _parse_motion(problems, "%s.motion" % path, prop.get("motion"), targets, row, prop_mode)
        exit_spec = parse_exit(problems, "%s.exit" % path, prop)

        reduced = prop.get("reduced")
        if reduced is not None:
            if not isinstance(reduced, dict):
                problems.add("%s.reduced" % path,
                             "must be an object like {\"duration\": 0} or {\"duration\": 120}")
            else:
                reduced = {"duration": _num(problems, "%s.reduced" % path, reduced, "duration",
                                            lo=0, hi=2000, required=False, default=0)}

        proposals.append({
            "id": pid,
            "name": name,
            "group": group,
            "order": order,
            "interaction": prop.get("interaction"),
            "mode": prop_mode,
            "why": prop.get("why"),
            "targets": targets,
            "motion": motion,
            "exit": exit_spec,
            "reduced": reduced,
        })

    if problems:
        raise SpecError(problems)

    title = raw.get("title") or ("%s - motion preview" % (screen.get("name") or "Screen"))
    summary = raw.get("summary")
    return {
        "title": title,
        "summary": summary,
        "screen": {
            "name": screen.get("name") or "Screen",
            "mode": mode,
            "surface": screen.get("surface") or "light",
            "tokens": {
                "colors": colors,
                "family": family,
                "type": type_roles,
                "radii": radii,
                "unit": unit,
            },
            "frame": frame,
            "blocks": blocks,
        },
        "proposals": proposals,
    }
