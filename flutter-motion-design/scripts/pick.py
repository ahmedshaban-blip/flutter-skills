#!/usr/bin/env python3
"""Resolve a screen inventory against the motion catalogue.

Usage: pick.py INVENTORY [--mode calm|medium|bold] [--json] [--plan-json PATH]

Prints five lines: header, hero, motions, budget, next. --json prints the plan
as JSON and nothing else. Only the rows this inventory matches are ever shown;
the catalogue itself never enters the model's context.

Exit codes: 0 ok, 2 bad inventory, 3 unknown element or event.
"""
import json
import os
import re
import sys

MODES = ("calm", "medium", "bold")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COSTS = {"A": 99, "B": 99, "C": 1}
KEYS = ("id", "element", "event", "target", "d", "curve", "pkg", "cost", "tier", "reduced", "not_for")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def table(text, start, stop, width):
    out = []
    for line in text.split(start, 1)[1].split(stop, 1)[0].splitlines():
        if line.startswith("| ") and set(line) - set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == width and cells[0].lower() not in ("id", "pkg", "widget", "mode", "surface"):
                out.append(cells)
    return out


def vocab(text):
    found = re.findall(r"### (?:Elements|Events)\n\n`([^`]+)`", text)
    return [x.strip() for x in found[0].split(",")], [x.strip() for x in found[1].split(",")]


def inventory(path):
    items, meta, bad = [], {}, []
    for n, raw in enumerate(read(path).splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [x.strip() for x in line.split(":", 1)]
        if key in ("screen", "mode", "platforms", "hero", "allow"):
            meta[key] = val
        else:
            items += [(key, ev, n) for ev in [e.strip() for e in val.split(",") if e.strip()]]
    if not items:
        bad.append("inventory lists no element/event pairs")
    return items, meta, bad


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    path = argv[0]
    mode = argv[argv.index("--mode") + 1] if "--mode" in argv else None
    plan_path = argv[argv.index("--plan-json") + 1] if "--plan-json" in argv else None
    cat = read("references", "catalogue.md")
    pkgs = {c[0]: dict(zip(("version", "published", "platforms", "verdict"), (c[1], c[2], c[5], c[6])))
            for c in table(read("references", "packages.md"), "## Packages", "## Notes", 7)}
    elements, events = vocab(cat)
    catalogue = [dict(zip(KEYS, c)) for c in table(cat, "## Rows", "## Implicit widget index", 11)]
    items, meta, bad = inventory(path)
    mode = mode or meta.get("mode", "medium")
    if mode not in MODES:
        bad.append("mode must be calm, medium or bold, got %r" % mode)
    bad += ["line %d: unknown element %r" % (n, el) for el, _, n in items if el not in elements]
    bad += ["line %d: unknown event %r" % (n, ev) for _, ev, n in items if ev not in events]
    if bad:
        print("inventory rejected:\n  " + "\n  ".join(bad), file=sys.stderr)
        if any("unknown" in b for b in bad):
            print("known elements: " + ", ".join(elements), file=sys.stderr)
            print("known events: " + ", ".join(events), file=sys.stderr)
            return 3
        return 2

    hero_want, budget = meta.get("hero", "none"), dict(COSTS)
    if meta.get("allow") == "heavy":
        budget["C"] = 99
    chosen, excluded, seen, alternatives, animated = [], [], set(), [], 0
    for el, ev, _ in items:
        cands = [r for r in catalogue
                 if el in [x.strip() for x in r["element"].split(",")] and ev in [x.strip() for x in r["event"].split(",")]]
        if not cands:
            excluded.append({"id": "%s/%s" % (el, ev), "reason": "no catalogue row for this pair"})
            continue
        taken = False
        for row in cands:
            dur = [p.strip() for p in row["d"].split("/")][MODES.index(mode)] if len(row["d"].split("/")) == 3 else "?"
            if dur == "?":
                raise SystemExit("row %s has a bad duration: %s" % (row["id"], row["d"]))
            why = ("hero motion, inventory hero is %s" % hero_want if row["tier"] == "hero" and hero_want != el
                   else "not used in %s mode" % mode if dur == "-"
                   else "cost %s budget spent, set allow: heavy to lift" % row["cost"] if budget[row["cost"]] <= 0
                   else "over the 12-motion budget" if int(dur) > 0 and animated >= 12
                   else None)
            if taken:
                alternatives.append({"id": row["id"], "for": "%s/%s" % (el, ev)})
                continue
            if why:
                excluded.append({"id": row["id"], "reason": why})
                continue
            budget[row["cost"]] -= 1
            seen.add(row["id"])
            animated += int(dur) > 0
            ex = os.path.join(ROOT, "examples", row["id"] + ".dart")
            chosen.append(dict(row, duration_ms=int(dur),
                               example=os.path.relpath(ex, ROOT) if os.path.exists(ex) else None))
            taken = True
    heroes = [m["id"] for m in chosen if m["tier"] == "hero"]
    for extra in heroes[1:]:
        chosen = [m for m in chosen if m["id"] != extra]
        excluded.append({"id": extra, "reason": "only one hero per screen"})
    used = sorted({m["pkg"] for m in chosen if m["pkg"] != "core"})
    plan = {"screen": meta.get("screen", os.path.basename(path)), "mode": mode,
            "platforms": [p.strip() for p in meta.get("platforms", "").split(",") if p.strip()],
            "hero": heroes[0] if heroes else "none", "motions": chosen, "excluded": excluded,
            "alternatives": alternatives,
            "packages": {p: pkgs.get(p, {"version": "?", "verdict": "unknown package"}) for p in used},
            "budget": {"controllers_max": sum(1 for m in chosen if m["duration_ms"] > 0),
                       "cost_profile": "".join(sorted(m["cost"] for m in chosen))}}
    if plan_path:
        with open(plan_path, "w", encoding="utf-8") as fh:
            json.dump(plan, fh, indent=2)
            fh.write("\n")
    if "--json" in argv:
        print(json.dumps(plan, indent=2))
        return 0
    print("mode %s · %d motions · cost %s · pkg %s" % (mode, len(chosen), plan["budget"]["cost_profile"] or "-",
          ", ".join("%s@%s" % (p, pkgs[p]["version"]) for p in used) if used else "none"))
    print("hero %s" % plan["hero"])
    print("motions " + (" ".join("%s(%d)" % (m["id"], m["duration_ms"]) for m in chosen) or "none"))
    print("budget %d controllers · %d excluded · %d alternatives · reduced: %s" % (
        plan["budget"]["controllers_max"], len(excluded), len(alternatives),
        ", ".join(sorted({m["reduced"] for m in chosen})) or "-"))
    print("next plan.json for targets and exclusions; examples: " + (" ".join(m["example"] for m in chosen if m["example"]) or "none for these rows"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
