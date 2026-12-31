#!/usr/bin/env python3
"""hillclimb.py - score/compare/tally for a screenshot-judged UI climb. No delegate, no council.

Subcommands
  plan         <run-dir> [--screen NAME] [--criteria a,b,c] [--rounds 4] [--themes light,dark]
  discover     <run-dir> [--emu|--device] [--limit N] [--all] [--xml-file PATH]
  state        <run-dir> <list|add|remove|clear> [...]
  shots        <run-dir> <label> [--both|--emu|--device] [--scroll auto|0|N] [--resume] [--stitch] [--themes ...]
  size         <image> [max-side]                     downscale an image for upload
  brief        <run-dir> <label> [--compare OLD] [--no-clip] [--strict-delta|--all-states]
  save         <run-dir> <label> [reply] [--compare OLD] [--clip]
  diff         <run-dir> <kept-round> <new-round> [--fast]
  start        <run-dir> [...]                        capture + prompt: round 0 scores, rounds >= 1 blind A/B; --label final reuses the last kept captures
  finish       <run-dir> <label> [reply] [--clip] [--compare [REPLY]] [--skeptic REPLY] [--api ...]
  settle       <run-dir> [decision] [--list|--clear]  record settled design decisions
  preflight    <dart-path> [--strict]                 0-token static Flutter UI check
  lint         <run-dir> [--path lib] [--strict]      free design lint; writes lint.json before judging
  logs         <run-dir> [--round N]
  compare-html <run-dir> [label] [--kept N] [--summary] [--all-rounds] [--embed] [--open]
  status       <run-dir>
  next         <run-dir>
  locate       <run-dir> <label>

Exit code 3 means "decision still pending": a reply was missing or refused.
"""
import argparse
import base64
import hashlib
import html
import io
import json
import os
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import time
import xml.etree.ElementTree as ElementTree
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

PENDING = 3
CLI = os.environ.get("HILLCLIMB_BIN", "hillclimb")
# One reviewer agrees with itself on the same images, so the score floor is a constant,
# never a measured second pass.
NOISE = 1
AUTO_SCROLL_MAX_PAGES = 5


def _use_color():
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _bold(text):
    return f"\033[1m{text}\033[0m" if _use_color() else str(text)


def _esc(val):
    return html.escape(str(val if val is not None else ""), quote=True)


def nxt(sub, root, rest=""):
    """A copy-pasteable next command. The `hc` wrapper already knows the run dir."""
    tail = "" if CLI == "hc" else f" {root}"
    return f"{CLI} {sub}{tail}" + (f" {rest}" if rest else "")


PROFILES = {
    "small": (360, 640, 1.0),
    "normal": (411, 891, 2.625),
    "large": (430, 932, 3.0),
}
DEFAULT_THEMES = ("light", "dark")


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


UNSET = "UNSET"


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dump(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(value, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def config_for(root):
    cfg = load(os.path.join(root, "config.json"))
    if cfg is None:
        print(f"WARNING: {root}/config.json is missing - run `hillclimb plan {root} --screen ... "
              f"--criteria ...` first. Falling back to unset values; the prompt will say \"{UNSET}\" "
              f"where your answers belong.", file=sys.stderr)
        return {"screen": UNSET, "criteria": [], "rounds": 4, "themes": list(DEFAULT_THEMES), "states": [], "missing": True}
    return cfg


def rd(root, label):
    return os.path.join(root, "rounds", label)


def parse_themes(raw, cfg=None):
    if raw:
        items = [t.strip().lower() for t in raw.split(",") if t.strip()]
        valid = [t for t in items if t in ("light", "dark")]
        if not valid:
            die(f"invalid --themes '{raw}'; use light, dark, or light,dark")
        return valid
    if cfg and cfg.get("themes"):
        return list(cfg["themes"])
    return list(DEFAULT_THEMES)


def _parse_scroll_arg(raw):
    """Parse --scroll value into (mode, max_steps): ('auto', 5) or ('fixed', N)."""
    if raw is None:
        return "auto", AUTO_SCROLL_MAX_PAGES
    val = str(raw).strip().lower()
    if val in ("auto", "all"):
        return "auto", AUTO_SCROLL_MAX_PAGES
    if val in ("off", "none", "false", "no", "0"):
        return "fixed", 0
    try:
        n = int(val)
    except ValueError:
        die(f"invalid --scroll '{raw}'; use auto, 0/off, or a positive integer (e.g. --scroll 3)")
    if n < 0:
        die(f"invalid --scroll '{raw}'; must be >= 0")
    return "fixed", n


def format_settled(cfg):
    raw = cfg.get("settled")
    if not raw:
        return "(none yet)"
    if isinstance(raw, list):
        return "\n".join(f"- {item}" for item in raw) if raw else "(none yet)"
    return str(raw)


def _slugify(name):
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(name or "").strip().lower()).strip("-_")
    return slug or "state"


# ---------- cross-platform clipboard helpers ----------

def _clip_copy(text):
    try:
        if sys.platform.startswith("win"):
            p = subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
                               input=text, text=True, capture_output=True)
            if p.returncode == 0:
                return True
            p = subprocess.run(["clip"], input=text.encode("utf-16le"), capture_output=True)
            return p.returncode == 0
        if sys.platform == "darwin":
            return subprocess.run(["pbcopy"], input=text, text=True, capture_output=True).returncode == 0
        for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
            if shutil.which(cmd[0]):
                return subprocess.run(cmd, input=text, text=True, capture_output=True).returncode == 0
    except Exception:
        return False
    return False


def _clip_paste():
    try:
        if sys.platform.startswith("win"):
            p = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
                               capture_output=True, text=True)
            if p.returncode == 0:
                return p.stdout
        elif sys.platform == "darwin":
            p = subprocess.run(["pbpaste"], capture_output=True, text=True)
            if p.returncode == 0:
                return p.stdout
        else:
            for cmd in (["wl-paste", "--no-newline"], ["xclip", "-selection", "clipboard", "-o"], ["xsel", "--clipboard", "--output"]):
                if shutil.which(cmd[0]):
                    p = subprocess.run(cmd, capture_output=True, text=True)
                    if p.returncode == 0:
                        return p.stdout
    except Exception:
        pass
    die("could not read clipboard. Save the reply to a file and pass its path instead.")


# ---------- Pillow / image helpers ----------

def _has_pillow():
    try:
        from PIL import Image, ImageChops  # noqa: F401
        return True
    except ImportError:
        return False


def _pillow_version():
    """Installed Pillow version string, or None when Pillow is missing."""
    try:
        import PIL
    except ImportError:
        return None
    return getattr(PIL, "__version__", "unknown")


def _collect_images(base_dir):
    found = []
    if os.path.isdir(base_dir):
        for dirpath, _, files in os.walk(base_dir):
            for name in sorted(files):
                if name.lower().endswith((".png", ".jpg", ".jpeg")):
                    full = os.path.join(dirpath, name)
                    rel = os.path.relpath(full, base_dir)
                    found.append((rel, full))
    found.sort(key=lambda x: x[0])
    return found


def _golden_theme_for(rel_path):
    """Theme of a staged golden image: a light/dark folder in the path wins, then the file name."""
    parts = [p for p in re.split(r"[\\/]", rel_path) if p]
    for part in parts[:-1]:
        if part.lower() in ("light", "dark"):
            return part.lower()
    name = parts[-1].lower() if parts else ""
    if "dark" in name or "night" in name:
        return "dark"
    if "light" in name or "day" in name:
        return "light"
    return "light"


def _stage_golden_images(src_dir, dst_dir):
    """Copy golden/widget-test images into shots/<label>/<theme>/ and return [(theme, path)].

    This is the layout `--golden` reads: shots/<label>/<theme>/<file>.png. The theme comes from a
    light/dark folder in the source path, else from the file name (…-light.png / …-dark.png), else light.
    """
    if not os.path.isdir(src_dir):
        die(f"--golden-from: {src_dir} is not a directory")
    staged = []
    for rel, full in _collect_images(src_dir):
        theme = _golden_theme_for(rel)
        flat = rel.replace(os.sep, "_").replace("/", "_")
        out = os.path.join(dst_dir, theme, flat)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copy2(full, out)
        staged.append((theme, out))
    if not staged:
        die(f"--golden-from: no .png/.jpg images under {src_dir}")
    return staged


def _prepare_upload_dir(src_dir, dst_dir, max_side=1100, only_rels=None):
    """Create a flat upload folder with downscaled copies (<= max_side px) so originals stay untouched.

    When `only_rels` is provided, only images whose relative path matches `only_rels` are staged.
    """
    if os.path.isdir(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir, exist_ok=True)
    imgs = _collect_images(src_dir)
    allow = {r.replace("\\", "/") for r in only_rels} if only_rels is not None else None
    out_paths = []
    use_pil = _has_pillow()
    for rel, full in imgs:
        norm_rel = rel.replace("\\", "/")
        if allow is not None and norm_rel not in allow:
            continue
        flat_name = rel.replace(os.sep, "_").replace("/", "_")
        out_path = os.path.join(dst_dir, flat_name)
        if use_pil:
            from PIL import Image
            im = Image.open(full)
            w, h = im.size
            scale = max_side / max(w, h)
            if scale < 1.0:
                im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
            im.save(out_path, optimize=True)
        else:
            shutil.copy2(full, out_path)
        out_paths.append(out_path)
    return out_paths


def _make_diff_heatmap(old_path, new_path, out_path):
    """Generate a 2-color directional pixel-diff heatmap (Red = old/removed, Cyan = new/added).

    Masks out OS status bar (top 4%) and navigation bar (bottom 5%) so clock/battery ticks
    do not pollute the diff. Returns (ok: bool, changed_pct: float).
    """
    if not _has_pillow():
        return False, 0.0
    try:
        from PIL import Image, ImageChops
        a = Image.open(old_path).convert("RGB")
        b = Image.open(new_path).convert("RGB")
        if a.size != b.size:
            b = b.resize(a.size, Image.BILINEAR)
        w, h = a.size

        ga = a.convert("L")
        gb = b.convert("L")
        gray_diff = ImageChops.difference(a, b).convert("L")
        changed_mask = gray_diff.point(lambda p: 255 if p > 14 else 0)

        # Mask OS status bar (~4% top) and system nav bar (~5% bottom)
        top_y = int(h * 0.04)
        bot_y = int(h * 0.95)
        if bot_y > top_y and h >= 64:
            changed_mask.paste(0, (0, 0, w, top_y))
            changed_mask.paste(0, (0, bot_y, w, h))
            active_pixels = max(1, w * (bot_y - top_y))
        else:
            active_pixels = max(1, w * h)

        changed_pixels = changed_mask.histogram()[255]
        changed_pct = round((changed_pixels / active_pixels) * 100.0, 1)

        # Detect light vs dark theme so "old foreground" vs "new foreground" maps cleanly
        sample = ga.resize((32, 32), Image.BILINEAR).tobytes()
        is_light = (sum(sample) / len(sample)) >= 128

        brighter_in_new = ImageChops.subtract(gb, ga)
        brighter_in_old = ImageChops.subtract(ga, gb)
        old_raw, new_raw = (brighter_in_new, brighter_in_old) if is_light else (brighter_in_old, brighter_in_new)

        # Soft ~45% alpha overlays over a 68%-brightness grayscale base so text stays legible
        old_alpha = ImageChops.multiply(changed_mask, old_raw.point(lambda p: 115 if p > 10 else 0))
        new_alpha = ImageChops.multiply(changed_mask, new_raw.point(lambda p: 120 if p > 10 else 0))

        # Hue-only changes (same luminance) default to the new-content cyan highlight
        either = ImageChops.lighter(old_alpha, new_alpha).point(lambda p: 255 if p > 0 else 0)
        hue_only = ImageChops.subtract(changed_mask, either).point(lambda p: 110 if p > 0 else 0)
        new_alpha = ImageChops.lighter(new_alpha, hue_only)

        dimmed = gb.point(lambda p: int(p * 0.68)).convert("RGB")
        red_layer = Image.new("RGB", (w, h), (255, 75, 75))
        cyan_layer = Image.new("RGB", (w, h), (0, 215, 190))

        out = Image.composite(red_layer, dimmed, old_alpha)
        out = Image.composite(cyan_layer, out, new_alpha)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        out.save(out_path, optimize=True)
        return True, changed_pct
    except Exception:
        return False, 0.0


def parse_locales(raw, cfg=None):
    """Parse comma-separated locale codes like 'en,ar' (or read from config). Empty = current app locale."""
    if raw is not None and str(raw).strip():
        vals = [c.strip().lower() for c in str(raw).split(",") if c.strip()]
        seen, out = set(), []
        for v in vals:
            if v not in seen:
                seen.add(v)
                out.append(v)
        return out
    if cfg and cfg.get("locales"):
        return list(cfg["locales"])
    return []


# ---------- plan & settle ----------

def cmd_plan(args):
    root = args.run_dir
    cfg_path = os.path.join(root, "config.json")
    themes = parse_themes(getattr(args, "themes", None))
    locales = parse_locales(getattr(args, "locales", None))
    reviewer_mode = getattr(args, "reviewer_mode", None)
    subagent_model = getattr(args, "subagent_model", None)
    motion = getattr(args, "motion", None)
    storage_state = getattr(args, "storage_state", None)
    return_mode = getattr(args, "return_mode", None)
    reload_method = getattr(args, "reload_method", None)
    vm_service_uri = getattr(args, "vm_service_uri", None)
    route = getattr(args, "route", None)
    base_tab = getattr(args, "base_tab", None)

    if os.path.exists(cfg_path):
        cfg = load(cfg_path)
        changed = False
        if getattr(args, "themes", None):
            cfg["themes"] = themes
            changed = True
        if getattr(args, "locales", None):
            cfg["locales"] = locales
            changed = True
        if reviewer_mode:
            cfg["reviewer_mode"] = reviewer_mode
            changed = True
        if subagent_model is not None:
            cfg["subagent_model"] = subagent_model
            changed = True
        if motion:
            cfg["motion"] = motion
            changed = True
        if storage_state:
            cfg["storage_state"] = storage_state
            changed = True
        if return_mode:
            cfg["return_mode"] = return_mode
            changed = True
        if reload_method:
            cfg["reload_method"] = reload_method
            changed = True
        if vm_service_uri is not None:
            cfg["vm_service_uri"] = vm_service_uri.strip()
            changed = True
        if route is not None:
            cfg["route"] = route
            changed = True
        if base_tab is not None:
            cfg["base_tab"] = base_tab
            changed = True
        if changed:
            dump(cfg_path, cfg)
        print(f"run already planned: {root}")
    else:
        criteria = [c.strip() for c in (args.criteria or "").split(",") if c.strip()]
        eff_reviewer = reviewer_mode or "manual"
        eff_return = return_mode or "manual"
        eff_reload = reload_method or "manual"
        cfg = {
            "screen": args.screen or "main screen",
            "criteria": criteria,
            "rounds": args.rounds,
            "themes": themes,
            "locales": locales,
            "states": [],
            "nav_steps": [],
            "settled": [],
            "motion": motion or "off",
            "storage_state": storage_state or "",
            "reviewer_mode": eff_reviewer,
            "subagent_model": subagent_model or ("pro" if eff_reviewer == "subagent" else ""),
            "return_mode": eff_return,
            "reload_method": eff_reload,
            "vm_service_uri": (vm_service_uri or "").strip(),
            "route": route or "",
            "base_tab": base_tab or "",
            "created": now(),
            "reviewer": (
                f"isolated subagent ({subagent_model or 'pro'}), fresh session, images + prompt only"
                if eff_reviewer == "subagent"
                else "vision API judge, one automated call per round"
                if eff_reviewer == "api"
                else "external vision pass, fresh chat, one per round"
            ),
        }
        dump(cfg_path, cfg)
    os.makedirs(os.path.join(root, "shots"), exist_ok=True)
    print(f"screen   : {cfg['screen']}")
    print(f"criteria : {', '.join(cfg['criteria']) or '(not set yet)'}")
    print(f"themes   : {', '.join(cfg.get('themes', DEFAULT_THEMES))}")
    if cfg.get("locales"):
        print(f"locales  : {', '.join(cfg['locales'])}")
    rm = cfg.get("reviewer_mode") or "manual"
    sm = cfg.get("subagent_model") or ""
    if rm == "subagent":
        print("reviewer : subagent" + (f" (model: {sm})" if sm else ""))
    elif rm == "api":
        detected = _detect_api_providers()
        print("reviewer : api" + (
            f" (provider: {detected[0][0]} via {detected[0][1]})" if detected
            else " (no key set yet: GEMINI_API_KEY, OPENAI_API_KEY or OPENROUTER_API_KEY)"
        ))
    else:
        print(f"reviewer : {rm}")
    rel = cfg.get("reload_method") or "manual"
    uri = cfg.get("vm_service_uri") or ""
    print(f"reload   : {rel}" + (f" ({uri})" if rel == "dds" and uri else ""))
    ret = cfg.get("return_mode") or "manual"
    print(f"return   : {ret}" + (f" (route: {cfg['route']})" if cfg.get("route") else ""))
    print(f"motion   : {cfg.get('motion') or 'off'}")
    print(f"storage  : {cfg.get('storage_state') or 'none'}")
    print(f"states   : {len(cfg.get('states') or [])} interactive state(s)")
    if cfg.get("nav_steps"):
        print(f"nav_steps: {len(cfg['nav_steps'])} step(s)")
    print(f"budget   : {cfg['rounds']} rounds")
    print(f"shots go : {os.path.join(root, 'shots')}/<label>/<theme>/")
    pillow_ver = _pillow_version()
    print(
        f"pillow   : {pillow_ver} (exact 0px-overlap scroll capture)" if pillow_ver
        else "pillow   : MISSING - scroll capture will be APPROXIMATE; `pip install Pillow` for exact pages"
    )


def cmd_settle(args):
    root = args.run_dir
    cfg_path = os.path.join(root, "config.json")
    cfg = load(cfg_path)
    if not cfg:
        die(f"no config.json in {root}; run start or plan first")
    existing = cfg.get("settled") or []
    if isinstance(existing, str):
        existing = [ln.lstrip("- ").strip() for ln in existing.splitlines() if ln.strip()]

    if args.clear:
        cfg["settled"] = []
        dump(cfg_path, cfg)
        print("cleared all settled decisions")
        return
    if args.decision:
        existing.append(args.decision.strip())
        cfg["settled"] = existing
        dump(cfg_path, cfg)
        print(f"settled #{len(existing)}: {args.decision.strip()}")
        return
    if not existing:
        print("(no settled decisions yet)")
    else:
        for idx, item in enumerate(existing, 1):
            print(f"  {idx}. {item}")


# ---------- Flutter Accessibility / uiautomator discovery, scrollable bounds & interactive states ----------

_BOUNDS_RE = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def _detect_scrollable_bounds(xml_text, screen_w=1080, screen_h=2400):
    """Find the primary vertical scrollable container (ListView / SingleChildScrollView) in Flutter's
    Accessibility XML and return its exact pixel vertical bounds (y1, y2), or None if not scrollable.

    Ignores small horizontal carousels by requiring height >= 35% of screen height and width >= 50%.
    """
    if not xml_text:
        return None
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None

    w = max(1, int(screen_w))
    h = max(1, int(screen_h))
    best = None
    best_area = 0

    for node in root.iter("node"):
        if node.attrib.get("scrollable") != "true":
            continue
        m = _BOUNDS_RE.search(node.attrib.get("bounds", ""))
        if not m:
            continue
        x1, y1, x2, y2 = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        nw, nh = x2 - x1, y2 - y1
        if nh < int(h * 0.35) or nw < int(w * 0.50):
            continue
        area = nw * nh
        if area > best_area:
            best_area = area
            best = (max(0, min(h, y1)), max(0, min(h, y2)))

    if best and (best[1] - best[0]) >= 80:
        return best
    return None


def _parse_uiautomator_xml(xml_text, screen_w=1080, screen_h=2400, include_chrome=False):
    """Parse Android AccessibilityNodeInfo XML emitted by Flutter's AccessibilityBridge.

    Flutter maps:
      - Semantics.identifier -> resource-id
      - Semantics.label / Tooltip -> content-desc
      - TextField value -> text
      - Semantics.rect -> bounds="[x1,y1][x2,y2]"
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        die(f"invalid uiautomator XML: {exc}")

    w = max(1, int(screen_w))
    h = max(1, int(screen_h))
    items = []
    seen = set()

    for node in root.iter("node"):
        clickable = node.attrib.get("clickable") == "true"
        checkable = node.attrib.get("checkable") == "true"
        cls = (node.attrib.get("class") or "").strip()
        is_input = (
            node.attrib.get("editable") == "true"
            or cls.endswith("EditText")
            or "edittext" in cls.lower()
        )
        enabled = node.attrib.get("enabled", "true") == "true"
        if not enabled or not (clickable or checkable or is_input):
            continue

        m = _BOUNDS_RE.search(node.attrib.get("bounds", ""))
        if not m:
            continue
        x1, y1, x2, y2 = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        if x2 <= x1 or y2 <= y1:
            continue

        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        rx, ry = round(cx / w, 4), round(cy / h, 4)

        # Skip OS status bar & system gesture navigation bar unless --all is requested
        if not include_chrome and (ry < 0.03 or ry > 0.96):
            continue

        res_id = (node.attrib.get("resource-id") or "").strip()
        desc = (node.attrib.get("content-desc") or "").strip()
        text = (node.attrib.get("text") or "").strip()
        label = desc or text

        if res_id:
            tap_type = "id"
            target = res_id
        elif label:
            tap_type = "label"
            target = label
        else:
            tap_type = "rel"
            target = f"{rx},{ry}"

        dedup_key = (tap_type, target, round(rx, 2), round(ry, 2))
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        items.append({
            "index": len(items) + 1,
            "tap_type": tap_type,
            "target": target,
            "is_input": is_input,
            "resource_id": res_id,
            "content_desc": desc,
            "text": text,
            "bounds": [x1, y1, x2, y2],
            "center": [cx, cy],
            "rel": [rx, ry],
        })
    return items


def _try_adb_dump_ui_xml(target=None):
    """Best-effort uiautomator XML dump returning (xml_text, err_msg) without exiting."""
    remote = "/sdcard/hc_ui_dump.xml"
    dump_res = adb(["shell", "uiautomator", "dump", remote], target)
    err = (dump_res.stderr or dump_res.stdout or b"").decode("utf-8", errors="ignore").strip()
    if dump_res.returncode != 0 or "could not get idle state" in err.lower():
        dump_res = adb(["shell", "uiautomator", "dump", "--compressed", remote], target)
        err = (dump_res.stderr or dump_res.stdout or b"").decode("utf-8", errors="ignore").strip()
    if dump_res.returncode != 0:
        return None, err or "uiautomator dump failed"
    cat_res = adb(["exec-out", "cat", remote], target)
    adb(["shell", "rm", "-f", remote], target)
    xml_text = (cat_res.stdout or b"").decode("utf-8", errors="ignore")
    start = xml_text.find("<?xml")
    if start < 0:
        start = xml_text.find("<hierarchy")
    if start < 0:
        return None, "uiautomator returned empty XML"
    return xml_text[start:], None


def _adb_dump_ui_xml(target=None):
    xml_text, err = _try_adb_dump_ui_xml(target)
    if xml_text is not None:
        return xml_text
    if err and "idle" in err.lower():
        die("uiautomator dump failed (could not get idle state): a continuous animation "
            "(e.g. CircularProgressIndicator or Shimmer) is blocking UiAutomator. "
            "Pause the animation / use a static fixture, or register the trigger via --tap-rel X,Y.")
    die(f"uiautomator dump failed: {err or 'ensure screen is unlocked and active'}")


def _pick_single_device(args):
    if not shutil.which("adb"):
        die("adb not found on PATH. Install Android platform-tools first.")
    devices = _adb_devices()
    if not devices:
        die("no device/emulator authorised. Run `adb devices` and accept the prompt on the phone.")
    if getattr(args, "emu", False):
        t = next((d for d in devices if d.startswith("emulator-")), None)
        if not t:
            die("no emulator attached")
        return t
    if getattr(args, "device", False):
        t = next((d for d in devices if not d.startswith("emulator-")), None)
        if not t:
            die("no physical device attached")
        return t
    if len(devices) > 1:
        die(f"multiple devices attached ({', '.join(devices)}); pass --emu or --device")
    return devices[0]


def cmd_discover(args):
    root = args.run_dir
    os.makedirs(root, exist_ok=True)
    xml_file = getattr(args, "xml_file", None)
    if xml_file:
        if not os.path.exists(xml_file):
            die(f"XML file not found: {xml_file}")
        xml_text = open(xml_file, encoding="utf-8", errors="ignore").read()
        w, h = 1080, 2400
    else:
        target = _pick_single_device(args)
        w, h = _adb_size(target)
        xml_text = _adb_dump_ui_xml(target)

    items = _parse_uiautomator_xml(xml_text, w, h, include_chrome=bool(getattr(args, "all", False)))
    scroll_bounds = _detect_scrollable_bounds(xml_text, w, h)
    out_path = os.path.join(root, "discovered.json")
    dump(out_path, {
        "screen_size": [w, h],
        "scrollable_bounds": list(scroll_bounds) if scroll_bounds else None,
        "count": len(items),
        "elements": items,
        "saved": now(),
    })

    if scroll_bounds:
        print(f"scrollable region: y=[{scroll_bounds[0]}..{scroll_bounds[1]}] ({scroll_bounds[1] - scroll_bounds[0]}px viewport)")
    else:
        print("scrollable region: none detected (static screen)")

    if not items:
        print("discover: 0 interactive elements found on screen.")
        return

    limit = getattr(args, "limit", 25)
    limit = 25 if limit is None else int(limit)
    shown = items if (limit <= 0 or len(items) <= limit) else items[:limit]

    print(f"discovered {len(items)} interactive element(s) ({w}x{h}) -> {out_path}:\n")
    for item in shown:
        idx = item["index"]
        ttype = item["tap_type"]
        tgt = item["target"]
        rx, ry = item["rel"]
        is_input = bool(item.get("is_input"))
        tag = "[input]" if is_input else f"[{ttype:<5}]"
        if ttype == "rel":
            kind = "(text input)" if is_input else "(unlabeled icon)"
            display = f"{kind} rel=({rx}, {ry})"
        else:
            display = f'"{tgt}"  rel=({rx}, {ry})'
        print(f"  #{idx:<2} {tag} {display}")
    if len(shown) < len(items):
        print(f"\n  ... showing first {len(shown)} of {len(items)} elements (full list in {out_path}; pass --limit 0 to print all)")

    # 0-token multi-step form detection (editable inputs + forward CTA like Continue/Next)
    input_items = [e for e in items if e.get("is_input")]
    next_cta = next(
        (e for e in items if not e.get("is_input") and re.search(
            r"\b(continue|next|proceed|step\s*2)\b|متابعة|التالي|استمرار",
            str(e.get("target") or ""), re.I,
        )),
        None,
    )
    if input_items and next_cta:
        fills = " ".join(f'--fill "#{e["index"]}=sample{i + 1}"' for i, e in enumerate(input_items[:3]))
        cta_idx = next_cta["index"]
        print("\nMulti-step form detected (editable field(s) + forward CTA). To capture the next step automatically:")
        state_args = f'add "step-2" --pick {cta_idx} {fills} --hide-keyboard --reset back'
        print(f"  {nxt('state', root, state_args)}")
    else:
        print("\nTo register a state (e.g. a BottomSheet, Dialog, or expandable card):")
        state_args = 'add "<state-name>" --pick 1 --reset back'
        print(f"  {nxt('state', root, state_args)}")


def _parse_rel_pair(raw):
    parts = [p.strip() for p in str(raw).split(",")]
    if len(parts) != 2:
        die(f"invalid relative coordinates '{raw}'; expected X,Y between 0.0 and 1.0 (e.g. 0.85,0.12)")
    try:
        rx, ry = float(parts[0]), float(parts[1])
    except ValueError:
        die(f"invalid numeric coordinates '{raw}'")
    if not (0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0):
        die(f"relative coordinates out of range [0.0..1.0]: {rx},{ry}")
    return [round(rx, 4), round(ry, 4)]


_DESTRUCTIVE_LABEL_RE = re.compile(
    r"\b(delete|remove|logout|log\s*out|sign\s*out|erase|destroy|deactivate|wipe)\b|حذف|تسجيل\s*الخروج|خروج",
    re.I,
)


def _parse_tap_spec(raw, disc):
    """Parse a single tap target: #N (discovered index), X,Y (relative), or label."""
    s = str(raw).strip()
    if not s:
        die("empty --pre-tap target")
    if s.startswith("#") and s[1:].isdigit():
        if not disc or not disc.get("elements"):
            die("--pre-tap with #N requires discovered.json; run `discover` first")
        idx = int(s[1:])
        match = next((e for e in disc["elements"] if int(e.get("index", 0)) == idx), None)
        if not match:
            die(f"--pre-tap element #{idx} not found in discovered.json (valid: 1..{len(disc['elements'])})")
        item = {"tap_type": match["tap_type"], "tap": match["target"]}
        if match.get("rel"):
            item["tap_rel"] = match["rel"]
        return item
    if "," in s:
        coord_s = s[4:].strip() if s.lower().startswith("rel:") else s
        parts = [p.strip() for p in coord_s.split(",")]
        if len(parts) == 2:
            try:
                rx, ry = float(parts[0]), float(parts[1])
                if 0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0:
                    return {"tap_type": "rel", "tap": f"{round(rx, 4)},{round(ry, 4)}", "tap_rel": [round(rx, 4), round(ry, 4)]}
            except ValueError:
                pass
    return {"tap_type": "label", "tap": s}


def _parse_fill_spec(raw, disc):
    """Parse --fill '<target>=<text>' where <target> is #N (discovered index), X,Y (relative), or label."""
    if "=" not in str(raw):
        die(f"invalid --fill '{raw}'; expected '<target>=<text>' (e.g. '#2=Ahmed Test' or 'Email=a@b.com')")
    lhs, text = str(raw).split("=", 1)
    lhs = lhs.strip()
    if not lhs:
        die(f"invalid --fill '{raw}': empty target before '='")
    if lhs.startswith("#") and lhs[1:].isdigit():
        if not disc or not disc.get("elements"):
            die("fill with #N requires discovered.json; run `discover` first")
        idx = int(lhs[1:])
        match = next((e for e in disc["elements"] if int(e.get("index", 0)) == idx), None)
        if not match:
            die(f"fill element #{idx} not found in discovered.json (valid: 1..{len(disc['elements'])})")
        item = {"tap_type": match["tap_type"], "tap": match["target"], "text": text}
        if match.get("rel"):
            item["tap_rel"] = match["rel"]
        return item
    if "," in lhs:
        coord_lhs = lhs[4:].strip() if lhs.lower().startswith("rel:") else lhs
        parts = [p.strip() for p in coord_lhs.split(",")]
        if len(parts) == 2:
            try:
                rx, ry = float(parts[0]), float(parts[1])
                if 0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0:
                    return {"tap_type": "rel", "tap": f"{round(rx, 4)},{round(ry, 4)}", "tap_rel": [round(rx, 4), round(ry, 4)], "text": text}
            except ValueError:
                pass
    return {"tap_type": "label", "tap": lhs, "text": text}


def _adb_escape_input_text(text):
    """Encode text for `adb shell input text`: spaces -> %s and shell metacharacters escaped."""
    escaped = str(text)
    for ch in ("\\", '"', "'", "(", ")", "&", "|", ";", "<", ">", "$", "`", "*", "?", "~"):
        escaped = escaped.replace(ch, f"\\{ch}")
    return escaped.replace(" ", "%s")


def cmd_state(args):
    root = args.run_dir
    cfg_path = os.path.join(root, "config.json")
    cfg = load(cfg_path)
    if not cfg:
        die(f"no config.json in {root}; run `start` or `plan` first")

    action = args.action
    states = list(cfg.get("states") or [])

    if action == "list":
        if not states:
            print("(no interactive states configured yet; run `discover` first)")
            return
        for idx, st in enumerate(states, 1):
            rel_txt = f" rel={st['tap_rel']}" if st.get("tap_rel") else ""
            sc_txt = f" scroll_before={st['scroll_before']}" if st.get("scroll_before") else ""
            pt_txt = f" pre_tap={len(st['pre_tap'])}" if st.get("pre_tap") else ""
            fl_txt = f" fill={len(st['fill'])}" if st.get("fill") else ""
            kb_txt = " hide_kb" if st.get("hide_keyboard") else ""
            print(f"  {idx}. {st['name']}  [{st.get('tap_type', 'label')}: {st.get('tap')}]{rel_txt}{sc_txt}{pt_txt}{fl_txt}{kb_txt}  reset={st.get('reset', 'back')}")
        return

    if action == "clear":
        cfg["states"] = []
        dump(cfg_path, cfg)
        print("cleared all interactive states")
        return

    if action == "remove":
        if not args.name:
            die("state remove requires <name>")
        slug = _slugify(args.name)
        kept_states = [s for s in states if _slugify(s.get("name")) != slug]
        if len(kept_states) == len(states):
            die(f"no state named '{args.name}'")
        cfg["states"] = kept_states
        dump(cfg_path, cfg)
        print(f"removed state: {slug}")
        return

    if action == "add":
        if not args.name:
            die("state add requires <name> (e.g. `state add filter-sheet --pick 2`)")
        slug = _slugify(args.name)
        reset = (args.reset or "back").strip()
        is_back_n = reset.startswith("back:") and reset[5:].isdigit() and int(reset[5:]) >= 1
        if reset not in ("back", "tap_again", "none") and not is_back_n and not reset.startswith("tap:"):
            die(f"invalid --reset '{reset}'; use back, back:N, tap_again, tap:<target>, or none")
        wait_ms = int(args.wait_ms or 550)
        scroll_before = max(0, int(getattr(args, "scroll_before", 0) or 0))

        tap_type = None
        tap_val = None
        tap_rel = _parse_rel_pair(args.tap_rel) if getattr(args, "tap_rel", None) else None

        if getattr(args, "pick", None) is not None:
            disc = load(os.path.join(root, "discovered.json"))
            if not disc or not disc.get("elements"):
                die(f"no discovered.json in {root}; run `discover` first or pass --tap / --tap-rel")
            idx = int(args.pick)
            match = next((e for e in disc["elements"] if int(e.get("index", 0)) == idx), None)
            if not match:
                die(f"element #{idx} not found in discovered.json (valid: 1..{len(disc['elements'])})")
            tap_type = match["tap_type"]
            tap_val = match["target"]
            tap_rel = tap_rel or match.get("rel")
        elif getattr(args, "tap_id", None):
            tap_type = "id"
            tap_val = args.tap_id.strip()
        elif getattr(args, "tap", None):
            tap_type = "label"
            tap_val = args.tap.strip()
        elif tap_rel is not None:
            tap_type = "rel"
            tap_val = f"{tap_rel[0]},{tap_rel[1]}"
        else:
            die("state add needs one of: --pick N, --tap \"Label\", --tap-id \"id\", or --tap-rel X,Y")

        # 0-token safety guard for destructive-looking labels (Delete, Logout, Sign Out, etc.)
        if _DESTRUCTIVE_LABEL_RE.search(str(tap_val or "")):
            if reset in ("none", "tap_again"):
                die(
                    f"safety block: '{tap_val}' looks destructive; --reset '{reset}' is forbidden. "
                    f"Only automate if it opens a safe confirmation dialog/sheet, and pass --reset back "
                    f"(or --reset back:2 / --reset \"tap:Cancel\")."
                )
            print(
                f"SAFETY NOTE: '{tap_val}' matched a destructive keyword — ensure it opens a confirmation "
                f"dialog/sheet first (hillclimb will dismiss it via reset={reset} and never tap confirm).",
                file=sys.stderr,
            )

        entry = {
            "name": slug,
            "tap": tap_val,
            "tap_type": tap_type,
            "reset": reset,
            "wait_ms": wait_ms,
        }
        if tap_rel is not None:
            entry["tap_rel"] = tap_rel
        if _has_rtl_chars(tap_val) and "|" not in str(tap_val):
            entry["rtl"] = True
        if scroll_before > 0:
            entry["scroll_before"] = scroll_before
        raw_pre_taps = list(getattr(args, "pre_tap", None) or [])
        if raw_pre_taps:
            disc = load(os.path.join(root, "discovered.json"))
            entry["pre_tap"] = [_parse_tap_spec(pt, disc) for pt in raw_pre_taps]
        raw_fills = list(getattr(args, "fill", None) or [])
        if raw_fills:
            disc = load(os.path.join(root, "discovered.json"))
            entry["fill"] = [_parse_fill_spec(f, disc) for f in raw_fills]
        if getattr(args, "hide_keyboard", False):
            entry["hide_keyboard"] = True

        replaced = False
        for i, existing in enumerate(states):
            if _slugify(existing.get("name")) == slug:
                states[i] = entry
                replaced = True
                break
        if not replaced:
            states.append(entry)

        cfg["states"] = states
        dump(cfg_path, cfg)
        verb = "updated" if replaced else "added"
        sc_note = f" scroll_before={scroll_before}" if scroll_before else ""
        print(f"{verb} state '{slug}': tap={tap_type}:{tap_val} reset={reset} wait={wait_ms}ms{sc_note}")
        return

    die(f"unknown state action '{action}'; use list, add, remove, or clear")


RTL_LOCALES = frozenset({"ar", "he", "iw", "fa", "ur", "ps", "sd", "yi", "dv"})


def _is_rtl_locale(locale_code):
    """Return True when a BCP-47 locale code (e.g. 'ar', 'ar_EG') is right-to-left."""
    if not locale_code:
        return False
    lang = re.split(r"[-_]", str(locale_code).strip().lower())[0]
    return lang in RTL_LOCALES


def _has_rtl_chars(text):
    """Return True when text contains Arabic/Hebrew/Syriac RTL script characters."""
    for ch in str(text or ""):
        cp = ord(ch)
        if (0x0590 <= cp <= 0x08FF) or (0xFB1D <= cp <= 0xFDFF) or (0xFE70 <= cp <= 0xFEFF):
            return True
    return False


def _find_node_coords(items, tap_type, target):
    """Find matching element center [x, y] from parsed uiautomator elements.

    Supports `|`-separated multi-locale aliases (e.g. "Save|حفظ").
    """
    raw = str(target or "").strip()
    if not raw:
        return None
    candidates = [c.strip() for c in raw.split("|") if c.strip()] or [raw]

    if tap_type == "id":
        for needle in candidates:
            for e in items:
                rid = e.get("resource_id") or ""
                if rid == needle or rid.endswith("/" + needle):
                    return e["center"]

    lows = [c.lower() for c in candidates]
    # Exact match on content-desc or text first
    for needle_low in lows:
        for e in items:
            desc = (e.get("content-desc") or e.get("content_desc") or "").lower()
            txt = (e.get("text") or "").lower()
            if desc == needle_low or txt == needle_low:
                return e["center"]
    # Substring fallback
    for needle_low in lows:
        for e in items:
            desc = (e.get("content-desc") or e.get("content_desc") or "").lower()
            txt = (e.get("text") or "").lower()
            if needle_low in desc or needle_low in txt:
                return e["center"]
    return None


def _resolve_state_tap(state, target, w, h, xml_cache, current_locale=None):
    """Resolve pixel coordinates [x, y] to open an interactive state on device.

    Automatically mirrors `tap_rel` horizontally when `current_locale` has opposite
    text directionality (LTR <-> RTL) from the state's registered direction (`rtl`).
    """
    tap_type = state.get("tap_type", "label")
    tap_val = state.get("tap", "")
    tap_rel = state.get("tap_rel")

    def _rel_px():
        rx, ry = float(tap_rel[0]), float(tap_rel[1])
        if current_locale is not None:
            cur_rtl = _is_rtl_locale(current_locale)
            st_rtl = bool(state.get("rtl", False))
            if cur_rtl != st_rtl:
                rx = round(1.0 - rx, 4)
        return [int(rx * w), int(ry * h)]

    if tap_type == "rel" and tap_rel:
        return _rel_px()

    if xml_cache[0] is None:
        xml_text = _adb_dump_ui_xml(target)
        xml_cache[0] = _parse_uiautomator_xml(xml_text, w, h, include_chrome=True)

    coords = _find_node_coords(xml_cache[0], tap_type, tap_val)
    if coords:
        return coords
    if tap_rel:
        return _rel_px()
    return None


# ---------- ADB & pixel-exact scroll alignment ----------

def adb(args_list, device=None):
    cmd = ["adb"] + (["-s", device] if device else []) + args_list
    return subprocess.run(cmd, capture_output=True)


def _adb_size(device=None):
    out = adb(["shell", "wm", "size"], device).stdout.decode("utf-8", errors="ignore")
    m = re.search(r"(\d+)x(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (1080, 2400)


def _adb_screencap(device=None):
    png = adb(["exec-out", "screencap", "-p"], device)
    if png.returncode != 0 or not png.stdout:
        die("screencap failed - is the device unlocked and awake?")
    return png.stdout.encode("latin-1") if isinstance(png.stdout, str) else png.stdout


def _adb_devices():
    listed = subprocess.run(["adb", "devices", "-j"], capture_output=True, text=True)
    if listed.returncode == 0 and listed.stdout.strip().startswith("{"):
        try:
            devs = [d["serial"] for d in json.loads(listed.stdout).get("devices", []) if d.get("state") == "device"]
            if devs:
                return devs
        except json.JSONDecodeError:
            pass
    plain = subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout or ""
    devices = []
    for line in plain.splitlines()[1:]:
        parts = line.strip().split()
        if len(parts) >= 2 and parts[1] == "device":
            devices.append(parts[0])
    return devices


def _content_fingerprint(png_bytes):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        w, h = im.size
        crop = im.crop((0, int(h * 0.10), w, int(h * 0.88)))
        return hashlib.sha256(crop.tobytes()).hexdigest()
    except Exception:
        return hashlib.sha256(png_bytes).hexdigest()


def _theme_fingerprints(shots_dir):
    """Map theme -> one content fingerprint over that theme's images (order-independent)."""
    by_theme = {}
    for rel, full in _collect_images(shots_dir):
        parts = re.split(r"[\\/]", rel)
        theme = next((p for p in parts if p in ("light", "dark")), parts[0])
        with open(full, "rb") as fh:
            by_theme.setdefault(theme, []).append(_content_fingerprint(fh.read()))
    return {t: hashlib.sha256("".join(sorted(v)).encode()).hexdigest() for t, v in by_theme.items()}


def phantom_guard(root, label, kept):
    """True when every shared theme is identical to the kept round: a change that did not land."""
    new_fp = _theme_fingerprints(os.path.join(root, "shots", label))
    old_fp = _theme_fingerprints(os.path.join(root, "shots", kept))
    shared = sorted(set(new_fp) & set(old_fp))
    changed = [t for t in shared if new_fp[t] != old_fp[t]]
    if shared and not changed:
        print(f"PHANTOM: new capture is identical to kept round {kept} \u2014 fix the build/capture before judging")
        return True
    if changed:
        print(f"changed themes vs round {kept}: {', '.join(changed)}")
    else:
        print(f"no matching themes with round {kept}; proceeding")
    return False


def _to_gray_strip(im, width=96, scale_y=1, margin_x_pct=0.06):
    """Grayscale strip cropping left/right margins (6%) so LTR/RTL scrollbars do not corrupt matching."""
    from PIL import Image
    w, h = im.size
    if margin_x_pct > 0 and w >= 40:
        mx = int(w * margin_x_pct)
        im = im.crop((mx, 0, w - mx, h))
    nh = max(1, h // scale_y)
    return im.convert("L").resize((width, nh), Image.BILINEAR)


def _detect_static_chrome(prev_im, curr_im):
    from PIL import ImageChops
    h = prev_im.size[1]
    stride = 96
    ga = _to_gray_strip(prev_im, width=stride, scale_y=1)
    gb = _to_gray_strip(curr_im, width=stride, scale_y=1)
    diff = ImageChops.difference(ga, gb).tobytes()

    min_top, max_top = int(h * 0.04), int(h * 0.30)
    header_h = min_top
    for y in range(min_top, max_top):
        row = diff[y * stride:(y + 1) * stride]
        if (sum(row) / stride) > 3.0:
            header_h = y
            break

    min_bot, max_bot = int(h * 0.70), int(h * 0.96)
    footer_y = max_bot
    for y in range(max_bot - 1, min_bot - 1, -1):
        row = diff[y * stride:(y + 1) * stride]
        if (sum(row) / stride) > 3.0:
            footer_y = y + 1
            break

    if footer_y - header_h < int(h * 0.35):
        return int(h * 0.10), int(h * 0.90)
    return header_h, footer_y


def _find_scroll_shift(prev_im, curr_im, header_h, footer_y):
    """Find exact vertical scroll shift in pixels using full-overlap matching with scrollbar margins cropped.

    Evaluating the entire overlapping viewport (not a single small band) prevents false matches on
    repeating card lists while remaining fast via coarse-to-fine search.
    """
    from PIL import ImageChops
    vp_h = footer_y - header_h
    if vp_h < 80:
        return None, 999.0

    w_strip = 96
    ga_full = _to_gray_strip(prev_im, width=w_strip, scale_y=1, margin_x_pct=0.06)
    gb_full = _to_gray_strip(curr_im, width=w_strip, scale_y=1, margin_x_pct=0.06)
    vp_diff = ImageChops.difference(
        ga_full.crop((0, header_h, w_strip, footer_y)),
        gb_full.crop((0, header_h, w_strip, footer_y)),
    ).tobytes()
    if (sum(vp_diff) / max(1, len(vp_diff))) < 1.2:
        return 0, 0.0

    scale = 4
    ga_c = _to_gray_strip(prev_im, width=w_strip, scale_y=scale, margin_x_pct=0.06)
    gb_c = _to_gray_strip(curr_im, width=w_strip, scale_y=scale, margin_x_pct=0.06)
    hc_top = header_h // scale
    hc_bot = min(ga_c.size[1], footer_y // scale)
    vpc_h = hc_bot - hc_top
    min_ov_c = max(10, vpc_h // 5)
    max_shift_c = vpc_h - min_ov_c
    if max_shift_c <= 2:
        return None, 999.0

    # Coarse full-overlap scan across every valid shift
    candidates = []
    for sc in range(1, max_shift_c + 1):
        ov_c = vpc_h - sc
        pa = ga_c.crop((0, hc_top + sc, w_strip, hc_bot))
        pb = gb_c.crop((0, hc_top, w_strip, hc_top + ov_c))
        d = ImageChops.difference(pa, pb).tobytes()
        candidates.append((sum(d) / max(1, len(d)), sc * scale))
    candidates.sort(key=lambda x: x[0])

    # Fine full-overlap refinement around top 5 coarse candidates
    min_ov = max(40, vp_h // 5)
    max_shift = vp_h - min_ov
    tested, best_shift, best_mae = set(), None, 999.0
    for _, approx in candidates[:5]:
        lo = max(2, approx - scale * 2)
        hi = min(max_shift, approx + scale * 2)
        for s in range(lo, hi + 1):
            if s in tested:
                continue
            tested.add(s)
            ov = vp_h - s
            ov_a = ga_full.crop((0, header_h + s, w_strip, footer_y))
            ov_b = gb_full.crop((0, header_h, w_strip, header_h + ov))
            d = ImageChops.difference(ov_a, ov_b).tobytes()
            mae = sum(d) / max(1, len(d))
            if mae < best_mae:
                best_mae, best_shift = mae, s

    if best_shift is None or best_mae > 14.0:
        return None, best_mae
    return best_shift, best_mae


def _compose_page(header_im, body_im, footer_im):
    from PIL import Image
    w = body_im.size[0]
    hh = header_im.size[1] if header_im else 0
    bh = body_im.size[1]
    fh = footer_im.size[1] if footer_im else 0
    canvas = Image.new("RGB", (w, hh + bh + fh))
    y = 0
    if header_im and hh > 0:
        canvas.paste(header_im, (0, y))
        y += hh
    canvas.paste(body_im, (0, y))
    y += bh
    if footer_im and fh > 0:
        canvas.paste(footer_im, (0, y))
    return canvas


def _vstack(strips):
    from PIL import Image
    w = strips[0].size[0]
    out = Image.new("RGB", (w, sum(im.size[1] for im in strips)))
    y = 0
    for im in strips:
        out.paste(im, (0, y))
        y += im.size[1]
    return out


def _slow_drag_down(cx, y_bot, y_top, dur_ms, target):
    adb(["shell", "input", "swipe", str(cx), str(y_bot), str(cx), str(y_top), str(dur_ms)], target)
    time.sleep(0.65)


def _wait_until_settled(target, min_wait=0.45, max_wait=2.5, interval=0.25):
    """Wait until two consecutive screenshots have identical fingerprints (animations / async PDF done).

    Returns the settled PNG bytes (0 extra tokens; avoids capturing mid-transition or blank async frames).
    """
    start = time.monotonic()
    if min_wait > 0:
        time.sleep(min_wait)
    prev_bytes = _adb_screencap(target)
    prev_fp = _content_fingerprint(prev_bytes)
    deadline = start + max(min_wait, max_wait)
    while time.monotonic() < deadline:
        time.sleep(interval)
        cur_bytes = _adb_screencap(target)
        cur_fp = _content_fingerprint(cur_bytes)
        if cur_fp == prev_fp:
            return cur_bytes
        prev_bytes, prev_fp = cur_bytes, cur_fp
    return prev_bytes


def _capture_interactive_states(states, target, theme, state_key, theme_dir, w, h, base_fp, taken,
                                current_locale=None, shot=None):
    """Open each configured interactive state (BottomSheet, Dialog, inline widget), capture it, and reset.

    Supports `scroll_before` (N swipes down before tapping, unwound after reset) for below-the-fold triggers,
    RTL coordinate mirroring via `current_locale`, settle-frame detection, 1-retry open verification,
    smart early-stop `back:N`, and an abort guard if reset fails to return to the base screen.
    """
    if not states:
        return
    top_xml_cache = [None]
    cx, y_bot, y_top = w // 2, int(h * 0.78), int(h * 0.20)

    def _unwind_scroll(n):
        for _ in range(n):
            adb(["shell", "input", "swipe", str(cx), str(y_top), str(cx), str(y_bot), "400"], target)
            time.sleep(0.45)

    for st in states:
        slug = _slugify(st.get("name"))
        scroll_before = max(0, int(st.get("scroll_before") or 0))
        pre_taps = list(st.get("pre_tap") or [])
        if scroll_before > 0:
            for _ in range(scroll_before):
                _slow_drag_down(cx, y_bot, y_top, 1000, target)

        pre_failed = False
        if pre_taps:
            for p_idx, pt in enumerate(pre_taps):
                pt_cache = top_xml_cache if (scroll_before == 0 and p_idx == 0) else [None]
                pcoords = _resolve_state_tap(pt, target, w, h, pt_cache, current_locale=current_locale)
                if not pcoords:
                    print(f"WARNING: {state_key} state '{slug}': could not find pre_tap target '{pt.get('tap')}', skipping",
                          file=sys.stderr)
                    pre_failed = True
                    break
                adb(["shell", "input", "tap", str(pcoords[0]), str(pcoords[1])], target)
                time.sleep(0.55)
        if pre_failed:
            _unwind_scroll(scroll_before)
            continue

        if scroll_before > 0 or pre_taps:
            local_cache = [None]
            coords = _resolve_state_tap(st, target, w, h, local_cache, current_locale=current_locale)
        else:
            coords = _resolve_state_tap(st, target, w, h, top_xml_cache, current_locale=current_locale)

        if not coords:
            print(f"WARNING: {state_key} state '{slug}': could not find target '{st.get('tap')}', skipping",
                  file=sys.stderr)
            if pre_taps and base_fp:
                # Dismiss any opened pre-tap sheet before continuing
                for _ in range(len(pre_taps)):
                    if _content_fingerprint(_adb_screencap(target)) == base_fp:
                        break
                    adb(["shell", "input", "keyevent", "4"], target)
                    time.sleep(0.45)
            _unwind_scroll(scroll_before)
            continue

        tx, ty = coords
        wait_s = max(0.15, int(st.get("wait_ms") or 550) / 1000.0)
        fill_steps = list(st.get("fill") or [])
        if fill_steps:
            fill_cache = top_xml_cache if scroll_before == 0 else [None]
            for fstep in fill_steps:
                fcoords = _resolve_state_tap(fstep, target, w, h, fill_cache, current_locale=current_locale)
                if not fcoords:
                    print(f"WARNING: {state_key} state '{slug}': could not find fill target '{fstep.get('tap')}'",
                          file=sys.stderr)
                    continue
                adb(["shell", "input", "tap", str(fcoords[0]), str(fcoords[1])], target)
                time.sleep(0.25)
                encoded = _adb_escape_input_text(fstep.get("text", ""))
                if encoded:
                    adb(["shell", "input", "text", encoded], target)
                    time.sleep(0.25)
            if st.get("hide_keyboard"):
                adb(["shell", "input", "keyevent", "4"], target)
                time.sleep(0.40)

        adb(["shell", "input", "tap", str(tx), str(ty)], target)
        st_bytes = _wait_until_settled(target, min_wait=wait_s, max_wait=max(2.0, wait_s + 1.5))
        if shot is not None:
            st_bytes = shot()

        # Verify the state actually opened (did not silently capture the base screen); retry once if unchanged
        if base_fp and _content_fingerprint(st_bytes) == base_fp:
            adb(["shell", "input", "tap", str(tx), str(ty)], target)
            st_bytes = _wait_until_settled(target, min_wait=wait_s, max_wait=max(2.0, wait_s + 1.5))
            if _content_fingerprint(st_bytes) == base_fp:
                print(
                    f"WARNING: {state_key} state '{slug}': screen unchanged after tap (retry failed), skipping",
                    file=sys.stderr,
                )
                _unwind_scroll(scroll_before)
                continue

        spath = os.path.join(theme_dir, f"state-{slug}.png")
        with open(spath, "wb") as fh:
            fh.write(st_bytes)
        taken.append((spath, theme, f"state-{slug}", target))
        print(f"captured {spath} (state '{slug}')")

        # Reset UI back to base screen (smart early stop for back:N prevents over-popping)
        reset = (st.get("reset") or "back").strip()
        if reset == "back":
            adb(["shell", "input", "keyevent", "4"], target)
            time.sleep(0.45)
        elif reset.startswith("back:") and reset[5:].isdigit():
            for _ in range(int(reset[5:])):
                adb(["shell", "input", "keyevent", "4"], target)
                time.sleep(0.45)
                if base_fp and _content_fingerprint(_adb_screencap(target)) == base_fp:
                    break
        elif reset == "tap_again":
            adb(["shell", "input", "tap", str(tx), str(ty)], target)
            time.sleep(0.45)
        elif reset.startswith("tap:"):
            r_target = reset[4:].strip()
            r_xml = [None]
            r_coords = _resolve_state_tap(
                {"tap_type": "label", "tap": r_target}, target, w, h, r_xml, current_locale=current_locale
            )
            if r_coords:
                adb(["shell", "input", "tap", str(r_coords[0]), str(r_coords[1])], target)
                time.sleep(0.45)

        _unwind_scroll(scroll_before)

        if base_fp and reset != "none":
            after_bytes = _wait_until_settled(target, min_wait=0.25, max_wait=1.2)
            if _content_fingerprint(after_bytes) != base_fp:
                print(
                    f"WARNING: {state_key} state '{slug}': screen did not return to base after reset={reset}; "
                    f"aborting remaining states for {state_key} to avoid wrong-screen captures",
                    file=sys.stderr,
                )
                break


def _warn_scroll_cap(root, state_key, effective_steps, last_step):
    """Print an agent-visible notice when scroll stops at the page cap before reaching the end."""
    print(
        f"SCROLL_CAP_REACHED: {state_key} stopped at cap ({effective_steps} extra page(s); "
        f"last_step={last_step}) while more content may remain below. "
        f"Ask the user whether to continue capturing with: "
        f"{nxt('start', root, '--resume --scroll 3')} (or re-run with a higher --scroll N)."
    )


_VM_URL_RE = re.compile(r"https?://(?:127\.0\.0\.1|localhost):(\d+)(/[^\s'\"<>]*)?")


def _discover_vm_service(target=None):
    """Best-effort discovery of a running Flutter app's Dart VM Service URL (0 tokens).

    Returns (http_base_url, forwarded_local_port_or_None). Never exits on failure.
    """
    env_url = (os.environ.get("HILLCLIMB_VM_SERVICE") or "").strip()
    if env_url:
        base = env_url.replace("ws://", "http://").replace("wss://", "https://")
        if base.endswith("/ws"):
            base = base[:-3]
        if not base.endswith("/"):
            base += "/"
        return base, None

    try:
        res = adb(["logcat", "-d", "-s", "flutter"], target)
        if res.returncode != 0:
            return None, None
        text = (res.stdout or b"").decode("utf-8", errors="ignore")
        matches = _VM_URL_RE.findall(text)
        if not matches:
            return None, None
        remote_port, auth_path = matches[-1]
        auth_path = auth_path or "/"
        if not auth_path.endswith("/"):
            auth_path += "/"
        fwd = adb(["forward", "tcp:0", f"tcp:{remote_port}"], target)
        if fwd.returncode != 0:
            return None, None
        local_port = (fwd.stdout or b"").decode("utf-8", errors="ignore").strip()
        if not local_port.isdigit():
            return None, None
        return f"http://127.0.0.1:{local_port}{auth_path}", local_port
    except Exception:
        return None, None


def _vm_service_call_extension(http_base, ext_name, params=None, timeout=3.0):
    """Invoke a Dart VM Service extension over HTTP JSON-RPC (Python stdlib only).

    Returns True when the extension exists and responds without error, False otherwise.
    """
    if not http_base:
        return False
    try:
        req = urllib.request.Request(f"{http_base}getVM", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            vm_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        isolates = (vm_data.get("result") or {}).get("isolates") or []
        if not isolates:
            return False
        isolate_id = isolates[0].get("id")
        if not isolate_id:
            return False
        q = {"isolateId": isolate_id}
        for k, v in (params or {}).items():
            q[str(k)] = str(v)
        qs = urllib.parse.urlencode(q)
        ext_req = urllib.request.Request(f"{http_base}{ext_name}?{qs}", method="GET")
        with urllib.request.urlopen(ext_req, timeout=timeout) as resp:
            ext_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        return "error" not in ext_data and "result" in ext_data
    except Exception:
        return False


def _cleanup_vm_forward(local_port, target=None):
    if local_port:
        try:
            adb(["forward", "--remove", f"tcp:{local_port}"], target)
        except Exception:
            pass


def _wait_for_theme_change_and_settle(target, pre_fp, min_wait=0.25, max_wait=4.0, interval=0.25):
    """Wait until the screen changes from `pre_fp` (theme repainted) AND stabilizes (2 matching frames).

    Adapts to device/emulator speed: returns fast on quick devices and keeps waiting up to `max_wait`
    on slow ones so dark/light captures are never taken mid-transition or before the repaint lands.
    Returns (changed: bool, settled_bytes: bytes | None).
    """
    start = time.monotonic()
    deadline = start + max(min_wait, max_wait)
    if min_wait > 0:
        time.sleep(min_wait)
    changed = False
    prev_bytes = None
    prev_fp = None
    while True:
        cur_bytes = _adb_screencap(target)
        cur_fp = _content_fingerprint(cur_bytes) if cur_bytes else None
        if not changed:
            if cur_fp is not None and cur_fp != pre_fp:
                changed = True
                prev_bytes, prev_fp = cur_bytes, cur_fp
        else:
            if cur_fp == prev_fp:
                return True, cur_bytes
            prev_bytes, prev_fp = cur_bytes, cur_fp
        if time.monotonic() >= deadline:
            return changed, prev_bytes or cur_bytes
        time.sleep(interval)


def _switch_app_theme(target, theme, vm_base=None):
    """Switch app theme: tries in-app `ext.hillclimb.setTheme` first, falls back to Android `uimode`.

    Uses adaptive visual-settle polling instead of a fixed sleep so slow emulators/screens finish
    repainting before capture.
    """
    pre_bytes = _adb_screencap(target)
    pre_fp = _content_fingerprint(pre_bytes) if pre_bytes else None
    if vm_base and _vm_service_call_extension(vm_base, "ext.hillclimb.setTheme", {"mode": theme}):
        if pre_fp is not None:
            _wait_for_theme_change_and_settle(target, pre_fp, min_wait=0.25, max_wait=4.0, interval=0.25)
        else:
            time.sleep(0.45)
        return "vm-extension"
    adb(["shell", "cmd", "uimode", "night", "yes" if theme == "dark" else "no"], target)
    if pre_fp is not None:
        _wait_for_theme_change_and_settle(target, pre_fp, min_wait=0.5, max_wait=4.5, interval=0.25)
    else:
        time.sleep(1.2)
    return "uimode"


def _switch_app_locale(target, locale_code, vm_base=None):
    """Switch app locale in-app via `ext.hillclimb.setLocale` (0 tokens). Returns 'vm-extension' or None."""
    if vm_base and _vm_service_call_extension(vm_base, "ext.hillclimb.setLocale", {"code": locale_code}):
        time.sleep(0.45)
        return "vm-extension"
    return None


def _normalize_vm_service_http(uri):
    """Normalize a Dart VM Service / DDS URI (ws:// or http://) into an HTTP base ending with '/'."""
    if not uri:
        return ""
    u = uri.strip()
    if u.startswith("ws://"):
        u = "http://" + u[5:]
    elif u.startswith("wss://"):
        u = "https://" + u[6:]
    if u.endswith("/ws"):
        u = u[:-3]
    elif u.endswith("/ws/"):
        u = u[:-4]
    if not u.endswith("/"):
        u += "/"
    return u


def _vm_service_ws_call_service(http_base, service_name, params=None, timeout=15.0):
    """Discover a registered DDS/VM Service alias and invoke it over WebSocket JSON-RPC.

    Returns (ok: bool, detail: str). Falls back cleanly if the socket closes or no alias exists.
    """
    if not http_base or not service_name:
        return False, "invalid service target"
    parsed = urllib.parse.urlparse(http_base)
    host = parsed.hostname
    if not host:
        return False, "invalid VM Service URI"
    is_tls = parsed.scheme == "https"
    port = parsed.port or (443 if is_tls else 80)
    ws_path = parsed.path.rstrip("/") + "/ws"

    raw_sock = None
    sock = None
    try:
        raw_sock = socket.create_connection((host, port), timeout=min(timeout, 5.0))
        sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=host) if is_tls else raw_sock
        sock.settimeout(min(timeout, 5.0))

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {ws_path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(handshake.encode("ascii"))

        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                return False, "websocket closed during handshake"
            buf += chunk
        header, buf = buf.split(b"\r\n\r\n", 1)
        if b"101" not in header.split(b"\r\n", 1)[0]:
            return False, "websocket upgrade rejected"

        def send_text(payload):
            data = json.dumps(payload).encode("utf-8")
            mask = os.urandom(4)
            frame = bytearray([0x81])
            n = len(data)
            if n < 126:
                frame.append(0x80 | n)
            elif n < 65536:
                frame.append(0x80 | 126)
                frame.extend(struct.pack("!H", n))
            else:
                frame.append(0x80 | 127)
                frame.extend(struct.pack("!Q", n))
            frame.extend(mask)
            frame.extend(bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
            sock.sendall(frame)

        def read_exact(k):
            nonlocal buf
            while len(buf) < k:
                chunk = sock.recv(4096)
                if not chunk:
                    raise EOFError("websocket closed")
                buf += chunk
            out, buf = buf[:k], buf[k:]
            return out

        def read_frame():
            b1, b2 = read_exact(2)
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", read_exact(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", read_exact(8))[0]
            mask = read_exact(4) if masked else None
            payload = read_exact(n)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            return opcode, payload

        send_text({"jsonrpc": "2.0", "id": 1, "method": "streamListen", "params": {"streamId": "Service"}})

        methods = []
        discover_deadline = time.monotonic() + min(timeout, 2.0)
        got_ack = False
        while time.monotonic() < discover_deadline:
            rem = max(0.05, discover_deadline - time.monotonic())
            sock.settimeout(min(0.4 if got_ack else rem, rem))
            try:
                opcode, payload = read_frame()
            except (socket.timeout, TimeoutError, EOFError):
                break
            if opcode == 0x8:
                break
            if opcode != 0x1:
                continue
            try:
                msg = json.loads(payload.decode("utf-8", errors="ignore"))
            except ValueError:
                continue
            if msg.get("id") == 1:
                got_ack = True
                continue
            if msg.get("method") == "streamNotify":
                ev = (msg.get("params") or {}).get("event") or {}
                if ev.get("kind") == "ServiceRegistered" and ev.get("service") == service_name:
                    m = ev.get("method")
                    if m and m not in methods:
                        methods.append(m)

        if not methods:
            return False, f"no '{service_name}' service registered on WebSocket"

        last_err = f"'{service_name}' failed on WebSocket"
        req_id = 100
        for method in methods:
            req_id += 1
            send_text({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}})
            call_deadline = time.monotonic() + timeout
            while time.monotonic() < call_deadline:
                sock.settimeout(max(0.1, call_deadline - time.monotonic()))
                try:
                    opcode, payload = read_frame()
                except (socket.timeout, TimeoutError, EOFError) as e:
                    last_err = str(e)
                    break
                if opcode == 0x8:
                    return False, last_err
                if opcode != 0x1:
                    continue
                try:
                    msg = json.loads(payload.decode("utf-8", errors="ignore"))
                except ValueError:
                    continue
                if msg.get("id") == req_id:
                    if "error" not in msg:
                        return True, method
                    err_obj = msg.get("error") or {}
                    last_err = err_obj.get("message") or str(err_obj)
                    break
        return False, last_err
    except Exception as e:
        return False, str(e)
    finally:
        for obj in (sock, raw_sock):
            if obj is not None:
                try:
                    obj.close()
                except Exception:
                    pass


def _dds_reload_sources(uri, restart=False, timeout=15.0):
    """Trigger real host-side Flutter recompile + Hot Reload/Restart via Flutter Tooling / DDS URI.

    Discovers the actual registered service alias (e.g. s1.reloadSources / s3.reloadSources) over
    WebSocket and invokes it via JSON-RPC, falling back to HTTP GET candidates if needed.
    """
    http_base = _normalize_vm_service_http(uri)
    if not http_base:
        return False, "no --vm-service-uri configured"
    try:
        req = urllib.request.Request(f"{http_base}getVM", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            vm_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        isolates = (vm_data.get("result") or {}).get("isolates") or []
        if not isolates:
            return False, "no running isolates reported by VM Service"
        main_iso = next(
            (i for i in isolates if "main" in (i.get("name") or "").lower()),
            isolates[0],
        )
        isolate_id = main_iso.get("id")
        if not isolate_id:
            return False, "missing isolateId from getVM"

        target_service = "hotRestart" if restart else "reloadSources"
        ws_ok, ws_detail = _vm_service_ws_call_service(
            http_base,
            target_service,
            params={"isolateId": isolate_id},
            timeout=timeout,
        )
        if ws_ok:
            return True, ws_detail

        fallbacks = (
            ["s0.hotRestart", "hotRestart", "ext.hillclimb.hotRestart"]
            if restart
            else ["s0.reloadSources", "hotReload"]
        )
        last_err = ws_detail
        for method in fallbacks:
            qs = urllib.parse.urlencode({"isolateId": isolate_id})
            url = f"{http_base}{method}?{qs}"
            try:
                r_req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(r_req, timeout=timeout) as resp:
                    r_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                if "error" not in r_data:
                    return True, method
                err_obj = r_data.get("error") or {}
                last_err = err_obj.get("message") or str(err_obj)
            except Exception as e:
                last_err = str(e)
        return False, last_err
    except Exception as e:
        return False, str(e)


def _vm_service_reload_sources(http_base, timeout=6.0):
    """Trigger Flutter Hot Reload via Dart VM Service `reloadSources` (0 tokens)."""
    if not http_base:
        return False
    try:
        req = urllib.request.Request(f"{http_base}getVM", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            vm_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        isolates = (vm_data.get("result") or {}).get("isolates") or []
        if not isolates:
            return False
        isolate_id = isolates[0].get("id")
        if not isolate_id:
            return False
        qs = urllib.parse.urlencode({"isolateId": isolate_id})
        r_req = urllib.request.Request(f"{http_base}reloadSources?{qs}", method="GET")
        with urllib.request.urlopen(r_req, timeout=timeout) as resp:
            r_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if "error" in r_data:
            return False
        # Reassemble Flutter widget tree after reloading sources
        _vm_service_call_extension(http_base, "ext.flutter.reassemble", {}, timeout=timeout)
        return True
    except Exception:
        return False


def _vm_service_navigate(http_base, route="", tab=""):
    """Navigate in-app via generic `ext.hillclimb.navigate` (0 tokens)."""
    params = {}
    if route:
        params["route"] = route
    if tab != "" and tab is not None:
        params["tab"] = str(tab)
    return bool(http_base and _vm_service_call_extension(http_base, "ext.hillclimb.navigate", params))


def _vm_service_reset_view(http_base, route="", tab=""):
    """Reset active view/tab/scroll in-app via generic `ext.hillclimb.resetView` (0 tokens)."""
    params = {}
    if route:
        params["route"] = route
    if tab != "" and tab is not None:
        params["tab"] = str(tab)
    return bool(http_base and _vm_service_call_extension(http_base, "ext.hillclimb.resetView", params))


def _replay_nav_steps(target, steps, current_locale=None):
    """Deterministically replay generic 0-token ADB nav_steps (tap, tap_rel, back, scroll, wait)."""
    w, h = _adb_size(target)
    for idx, step in enumerate(steps, 1):
        kind = step.get("kind") or "tap"
        wait_ms = int(step.get("wait_ms") or 600)
        if kind == "back":
            adb(["shell", "input", "keyevent", "4"], target)
        elif kind == "wait":
            pass
        elif kind == "scroll_up":
            adb(["shell", "input", "swipe", str(w // 2), str(int(h * 0.28)), str(w // 2), str(int(h * 0.82)), "350"], target)
        elif kind == "scroll_down":
            adb(["shell", "input", "swipe", str(w // 2), str(int(h * 0.78)), str(w // 2), str(int(h * 0.25)), "450"], target)
        elif kind == "tap_rel" and step.get("rel"):
            rx, ry = float(step["rel"][0]), float(step["rel"][1])
            adb(["shell", "input", "tap", str(int(rx * w)), str(int(ry * h))], target)
        elif kind == "tap" and step.get("label"):
            xml_text, _ = _try_adb_dump_ui_xml(target)
            items = _parse_uiautomator_xml(xml_text, w, h, include_chrome=True) if xml_text else []
            coords = _find_node_coords(items, "label", step["label"])
            if not coords:
                print(f"nav step #{idx}: could not find '{step['label']}' in uiautomator XML", file=sys.stderr)
                return False
            adb(["shell", "input", "tap", str(coords[0]), str(coords[1])], target)
        time.sleep(max(0.1, wait_ms / 1000.0))
    return True


def cmd_nav(args):
    """Manage and execute 0-token generic return-to-screen navigation steps."""
    root = args.run_dir
    cfg_path = os.path.join(root, "config.json")
    cfg = load(cfg_path)
    if not cfg:
        die(f"no config.json in {root}; run plan or start first")
    steps = list(cfg.get("nav_steps") or [])
    action = args.action

    if action == "list":
        print(f"return_mode: {cfg.get('return_mode') or 'manual'}")
        if cfg.get("route"):
            print(f"route      : {cfg['route']}")
        if cfg.get("base_tab") != "" and cfg.get("base_tab") is not None:
            print(f"base_tab   : {cfg['base_tab']}")
        if not steps:
            print("(no nav_steps registered)")
            return
        for i, st in enumerate(steps, 1):
            desc = st.get("label") or (f"rel={st['rel']}" if st.get("rel") else st.get("kind"))
            print(f"  {i}. [{st.get('kind')}] {desc}  wait={st.get('wait_ms', 600)}ms")
        return

    if action == "clear":
        cfg["nav_steps"] = []
        dump(cfg_path, cfg)
        print("cleared all nav_steps")
        return

    if action == "remove":
        if not args.index or not str(args.index).isdigit():
            die("provide 1-based step index: hc nav remove 1")
        idx = int(args.index) - 1
        if idx < 0 or idx >= len(steps):
            die(f"step #{idx + 1} out of range (1..{len(steps)})")
        removed = steps.pop(idx)
        cfg["nav_steps"] = steps
        dump(cfg_path, cfg)
        print(f"removed nav step #{idx + 1}: {removed}")
        return

    if action == "add":
        wait_ms = int(getattr(args, "wait_ms", 600) or 600)
        if getattr(args, "back", False):
            step = {"kind": "back", "wait_ms": wait_ms}
        elif getattr(args, "scroll_up", False):
            step = {"kind": "scroll_up", "wait_ms": wait_ms}
        elif getattr(args, "scroll_down", False):
            step = {"kind": "scroll_down", "wait_ms": wait_ms}
        elif getattr(args, "tap_rel", None):
            parts = [p.strip() for p in args.tap_rel.split(",")]
            if len(parts) != 2:
                die("--tap-rel expects X,Y (e.g. 0.5,0.3)")
            step = {"kind": "tap_rel", "rel": [float(parts[0]), float(parts[1])], "wait_ms": wait_ms}
        elif getattr(args, "tap", None):
            step = {"kind": "tap", "label": args.tap.strip(), "wait_ms": wait_ms}
        else:
            die("specify one of --tap, --tap-rel, --back, --scroll-up, --scroll-down")
        steps.append(step)
        cfg["nav_steps"] = steps
        dump(cfg_path, cfg)
        print(f"added nav step #{len(steps)}: {step}")
        return

    if action == "run":
        mode = getattr(args, "return_mode", None) or cfg.get("return_mode") or "auto"
        after_restart = bool(getattr(args, "after_restart", False))
        route = cfg.get("route") or ""
        base_tab = cfg.get("base_tab")
        if mode == "manual":
            print("return_mode=manual: return to the target screen manually before running `hc start`.")
            return
        target = _pick_single_device(args)
        vm_base, vm_port = _discover_vm_service(target)
        try:
            if mode in ("hook", "auto"):
                ok = (
                    _vm_service_navigate(vm_base, route=route, tab=base_tab)
                    if after_restart
                    else _vm_service_reset_view(vm_base, route=route, tab=base_tab)
                )
                if ok:
                    ext_used = "ext.hillclimb.navigate" if after_restart else "ext.hillclimb.resetView"
                    time.sleep(0.5)
                    print(f"returned to screen via {ext_used} (0 tokens)")
                    return
                if mode == "hook":
                    die(
                        f"return_mode=hook failed: {'ext.hillclimb.navigate' if after_restart else 'ext.hillclimb.resetView'} "
                        "not registered or VM Service unavailable."
                    )
            if mode in ("nav-steps", "auto"):
                if steps:
                    ok = _replay_nav_steps(target, steps)
                    if ok:
                        print(f"returned to screen via {len(steps)} nav_steps (0 tokens)")
                        return
                    die("nav_steps replay failed; verify screen state or update steps with `hc nav list`")
                elif not after_restart and base_tab:
                    # Lightweight 0-token reset on Hot Reload when only base_tab label is known
                    ok = _replay_nav_steps(target, [
                        {"kind": "tap", "label": str(base_tab), "wait_ms": 400},
                        {"kind": "scroll_up", "wait_ms": 300},
                    ])
                    if ok:
                        print(f"reset to base_tab '{base_tab}' via uiautomator (0 tokens)")
                        return
            print("no hook or nav_steps available; return to the target screen manually.")
        finally:
            _cleanup_vm_forward(vm_port, target)


def _find_dart_bin():
    """Find dart executable on PATH or common Flutter SDK locations (0 tokens)."""
    found = shutil.which("dart") or shutil.which("dart.bat")
    if found:
        return found
    home = os.path.expanduser("~")
    candidates = [
        r"C:\src\flutter\bin\dart.bat",
        r"C:\flutter\bin\dart.bat",
        r"C:\tools\flutter\bin\dart.bat",
        os.path.join(home, "flutter", "bin", "dart.bat"),
        os.path.join(home, "flutter", "bin", "dart"),
        os.path.join(home, "fvm", "default", "bin", "dart"),
        "/opt/homebrew/bin/dart",
        "/usr/local/bin/dart",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _analyze_modified_dart_files():
    """Run targeted 0-token `dart analyze` on git-modified .dart files."""
    try:
        diff = subprocess.run(
            ["git", "diff", "--name-only", "--", "*.dart"],
            capture_output=True, text=True, timeout=10,
        )
        files = [f.strip() for f in diff.stdout.splitlines() if f.strip() and os.path.isfile(f.strip())]
    except Exception:
        return ""
    if not files:
        return ""
    dart_bin = _find_dart_bin()
    if not dart_bin:
        return f"modified dart files ({len(files)}): {', '.join(files[:8])} (dart not found on PATH to auto-analyze)"
    try:
        res = subprocess.run(
            [dart_bin, "analyze", "--no-fatal-infos", *files],
            capture_output=True, text=True, timeout=30,
        )
    except Exception as exc:
        return f"auto-analyze skipped ({exc})"
    lines = [
        ln.strip() for ln in (res.stdout + "\n" + res.stderr).splitlines()
        if any(tag in ln for tag in ("error -", "warning -", "error •", "warning •"))
    ]
    if lines:
        summary = "\n  ".join(lines[:15])
        return f"ANALYZER_PROBLEMS ({len(lines)} issue(s) in {len(files)} modified file(s)):\n  {summary}\nACTION: fix these problems in the modified files and retry `hc reload` before asking the user."
    return f"auto-analyze clean on {len(files)} modified file(s); no Dart errors found."


def cmd_reload(args):
    """Trigger Hot Reload / Hot Restart according to reload_method and optionally return to the screen."""
    root = args.run_dir
    cfg_path = os.path.join(root, "config.json")
    cfg = load(cfg_path)
    if not cfg:
        die(f"no config.json in {root}; run plan or start first")
    want_restart = bool(getattr(args, "restart", False))
    method = getattr(args, "reload_method", None) or cfg.get("reload_method") or "manual"
    uri_override = getattr(args, "vm_service_uri", None)
    if uri_override:
        cfg["vm_service_uri"] = uri_override.strip()
        if not getattr(args, "reload_method", None) and method == "manual":
            method = "dds"
            cfg["reload_method"] = "dds"
        dump(cfg_path, cfg)
        _remember_vm_service_uri(root, cfg["vm_service_uri"])
    vm_uri = cfg.get("vm_service_uri") or ""

    if method == "flutter-run":
        key = "R" if want_restart else "r"
        action_name = "Hot Restart" if want_restart else "Hot Reload"
        print(f"FLUTTER_RUN_RELOAD: send '{key}' ({action_name}) to the background `flutter run` stdin.")
    elif method == "dds":
        if not vm_uri:
            die(
                "reload_method=dds requires --vm-service-uri <URI> "
                "(copy the VM Service URL from VS Code Debug Console)."
            )
        ok, detail = _dds_reload_sources(vm_uri, restart=want_restart)
        if ok:
            time.sleep(1.5 if want_restart else 0.7)
            action_name = "Hot Restart" if want_restart else "Hot Reload"
            print(f"triggered {action_name} + host recompile via DDS `{detail}` (0 tokens)")
        else:
            diag = _analyze_modified_dart_files()
            if diag:
                print(diag, file=sys.stderr)
            die(
                f"DDS reload failed ({detail}). "
                "Fix any ANALYZER_PROBLEMS above and retry `hc reload` first. "
                "Only if analyze is clean and reload still fails, pass the new Debug Console URL with --vm-service-uri."
            )
    else:
        key = "R" if want_restart else "r"
        action_name = "Hot Restart" if want_restart else "Hot Reload"
        print(f"reload_method=manual: press '{key}' (or the {action_name} icon in your IDE) before `hc start`.")
        print(f"  next launch, let the skill find the VM Service itself: `{_launch_command(root)}`")

    if not getattr(args, "no_return", False):
        cmd_nav(argparse.Namespace(
            run_dir=root, action="run",
            return_mode=getattr(args, "return_mode", None),
            after_restart=want_restart,
            emu=bool(getattr(args, "emu", False)),
            device=bool(getattr(args, "device", False)),
        ))


# ---------- optional motion recording (off / video / filmstrip / gif / apng) ----------

MOTION_MODES = ("off", "video", "filmstrip", "gif", "apng")
MOTION_FRAMES = 8
MOTION_INTERVAL_MS = 250
MOTION_GIF_MS = 120
MOTION_VIDEO_SECONDS = 5


def _motion_dir(root, label):
    return os.path.join(rd(root, label), "motion")


def _capture_motion_frames(target, count, interval_ms):
    """Grab `count` frames from the device, `interval_ms` apart. Pillow reads them, so nothing is decoded."""
    frames = []
    for index in range(count):
        if index:
            time.sleep(max(0.0, interval_ms / 1000.0))
        frames.append(_adb_screencap(target))
    return frames


def _compose_filmstrip(paths, out_path, gap=2, background=(16, 17, 21)):
    """One image: the frames side by side, each scaled to the same height."""
    from PIL import Image
    images = [Image.open(path).convert("RGB") for path in paths]
    height = min(image.height for image in images)
    scaled = [image.resize((max(1, round(image.width * height / image.height)), height), Image.LANCZOS)
              for image in images]
    width = sum(image.width for image in scaled) + gap * (len(scaled) - 1)
    strip = Image.new("RGB", (width, height), background)
    x = 0
    for image in scaled:
        strip.paste(image, (x, 0))
        x += image.width + gap
    strip.save(out_path, optimize=True)
    return out_path


def _compose_animation(paths, out_path, duration_ms=MOTION_GIF_MS, animated_png=False):
    """An animated GIF or APNG from the frames, both through Pillow."""
    from PIL import Image
    images = [Image.open(path).convert("RGB") for path in paths]
    if animated_png:
        images[0].save(out_path, format="PNG", save_all=True, append_images=images[1:],
                       duration=duration_ms, loop=0)
    else:
        images[0].save(out_path, format="GIF", save_all=True, append_images=images[1:],
                       duration=duration_ms, loop=0)
    return out_path


def _record_video(target, out_path, seconds=MOTION_VIDEO_SECONDS):
    """adb screenrecord on the device, then pull the mp4 into the round folder."""
    remote = "/sdcard/hillclimb-motion.mp4"
    proc = adb(["shell", "screenrecord", "--time-limit", str(int(seconds)), remote], target)
    if proc.returncode != 0:
        detail = (proc.stderr or b"").decode("utf-8", errors="ignore").strip()
        return False, detail or "adb shell screenrecord failed"
    pulled = adb(["pull", remote, out_path], target)
    adb(["shell", "rm", "-f", remote], target)
    if pulled.returncode != 0:
        detail = (pulled.stderr or b"").decode("utf-8", errors="ignore").strip()
        return False, detail or "adb pull failed"
    return True, out_path


def _capture_motion(root, label, target, mode, cfg=None, frames=MOTION_FRAMES, interval_ms=MOTION_INTERVAL_MS):
    """Record the screen next to the still captures. Never replaces them, never touches the review images."""
    mode = (mode or "off").strip().lower()
    if mode == "off":
        return None
    if mode not in MOTION_MODES:
        print(f"motion : unknown mode '{mode}'; use {', '.join(MOTION_MODES)}", file=sys.stderr)
        return None
    out_dir = _motion_dir(root, label)
    os.makedirs(out_dir, exist_ok=True)
    if mode == "video":
        out_path = os.path.join(out_dir, "screen.mp4")
        ok, detail = _record_video(target, out_path)
        if not ok:
            print(f"motion : video was not recorded ({detail}); the still captures are unaffected",
                  file=sys.stderr)
            return None
        print(f"motion : {os.path.relpath(out_path, root)} ({MOTION_VIDEO_SECONDS}s, adb screenrecord)")
        return out_path
    if not _has_pillow():
        print("motion : Pillow is required for filmstrip/gif/apng; install it with `pip install Pillow`. "
              "The still captures are unaffected.", file=sys.stderr)
        return None
    raw = _capture_motion_frames(target, frames, interval_ms)
    frame_paths = []
    for index, data in enumerate(raw, 1):
        path = os.path.join(out_dir, f"frame-{index:02d}.png")
        with open(path, "wb") as fh:
            fh.write(data)
        frame_paths.append(path)
    if mode == "filmstrip":
        out_path = _compose_filmstrip(frame_paths, os.path.join(out_dir, "filmstrip.png"))
    elif mode == "gif":
        out_path = _compose_animation(frame_paths, os.path.join(out_dir, "motion.gif"))
    elif mode == "apng":
        out_path = _compose_animation(frame_paths, os.path.join(out_dir, "motion.png"), animated_png=True)
    else:  # pragma: no cover - guarded above
        return None
    print(f"motion : {os.path.relpath(out_path, root)} ({len(frame_paths)} frames, {interval_ms}ms apart)")
    return out_path


def _capture_for_device(root, label, target, dev_prefix, themes, scroll_mode, scroll_steps, resume, want_stitch,
                        use_exact, out_dir, scroll_state, state_path, taken, stitched_files, states=None,
                        current_locale=None, src=None, hold_check=True, allow_transient=False,
                        auto_hold=True, session=None, cfg=None):
    states = list(states or [])
    need_size = (scroll_mode == "auto") or (scroll_steps > 0) or resume or bool(states)
    w, h = _adb_size(target) if need_size else (1080, 2400)
    cx, y_bot, y_top, dur = w // 2, int(h * 0.78), int(h * 0.25), 1250
    cache_dir = os.path.join(root, ".scroll_cache", label, dev_prefix or "default")
    vm_base, vm_local_port = _discover_vm_service(target)
    used_vm_theme = False
    paused_capture = False

    def shot():
        """One frame for the record: a plain screencap, or pause -> screencap -> resume once the run needs it."""
        if paused_capture and vm_base:
            data, _detail = _paused_screencap(target, vm_base)
            if data:
                return data
        return _adb_screencap(target)

    for theme in themes:
        state_key = f"{dev_prefix}/{theme}" if dev_prefix else theme
        theme_dir = os.path.join(out_dir, dev_prefix, theme) if dev_prefix else os.path.join(out_dir, theme)
        os.makedirs(theme_dir, exist_ok=True)
        if paused_capture:
            # The app walked off after the paused frame; come back to this screen before switching theme.
            ok, detail = _auto_hold_cycle(root, target, cfg or {}, vm_base, session=session, src=src)
            if not ok:
                print(f"{state_key}: cannot get back on the screen for this theme ({detail})", file=sys.stderr)
                break
        mode_src = _switch_app_theme(target, theme, vm_base=vm_base)
        if mode_src == "vm-extension":
            used_vm_theme = True
            print(f"{state_key}: switched theme in-app via ext.hillclimb.setTheme")

        prev_theme = scroll_state.get(state_key, {}) if resume else {}
        if resume and prev_theme.get("reached_end"):
            print(f"{state_key}: already reached end of page at step {prev_theme.get('last_step', 0)}, skipping")
            continue

        # Detect exact scrollable container bounds via uiautomator XML (0 tokens)
        locked_bounds = None
        effective_steps = scroll_steps
        if not resume and (scroll_mode == "auto" or scroll_steps > 0):
            xml_text, xml_err = _try_adb_dump_ui_xml(target)
            if xml_text:
                locked_bounds = _detect_scrollable_bounds(xml_text, w, h)
                if scroll_mode == "auto":
                    if locked_bounds:
                        effective_steps = scroll_steps
                        print(f"{state_key}: auto-scroll detected scrollable region y=[{locked_bounds[0]}..{locked_bounds[1]}] (max {effective_steps} pages)")
                    else:
                        effective_steps = 0
                        print(f"{state_key}: auto-scroll detected static screen (no vertical scroll needed)")
                elif locked_bounds:
                    print(f"{state_key}: locked scrollable bounds y=[{locked_bounds[0]}..{locked_bounds[1]}] from Semantics XML")
            elif scroll_mode == "auto":
                effective_steps = 0
                print(f"{state_key}: auto-scroll skipped (uiautomator unavailable: {xml_err}); pass --scroll N to force", file=sys.stderr)

        # Anchor swipe coordinates inside the detected scrollable container so we never drag a sticky header/footer
        if locked_bounds:
            lh, lf = locked_bounds
            lvp = lf - lh
            t_cx_def, t_y_bot_def, t_y_top_def = cx, int(lh + lvp * 0.80), int(lh + lvp * 0.25)
        else:
            t_cx_def, t_y_bot_def, t_y_top_def = cx, y_bot, y_top

        if not use_exact:
            if resume and prev_theme:
                sw = prev_theme.get("swipe", {})
                t_cx, t_y_bot, t_y_top, t_dur = sw.get("cx", t_cx_def), sw.get("y_bot", t_y_bot_def), sw.get("y_top", t_y_top_def), sw.get("duration_ms", dur)
                start_step = int(prev_theme.get("last_step", 0))
                prior_swipes = int(prev_theme.get("swipes_done", start_step))
                last_fp = prev_theme.get("last_fingerprint", "")
                last_image = prev_theme.get("last_image", os.path.join(state_key, "screen.png"))
                cur_bytes = _adb_screencap(target)
                cur_fp = _content_fingerprint(cur_bytes)
                replayed = 0
                if cur_fp != last_fp and prior_swipes > 0:
                    print(f"{state_key}: restoring scroll position ({prior_swipes} swipes)...")
                    for _ in range(prior_swipes):
                        _slow_drag_down(t_cx, t_y_bot, t_y_top, t_dur, target)
                        replayed += 1
                    cur_bytes = _adb_screencap(target)
                    cur_fp = _content_fingerprint(cur_bytes)
                prev_fp, swipes_done, swipes_to_unwind = cur_fp, prior_swipes, replayed
                base_fp = None
            else:
                t_cx, t_y_bot, t_y_top, t_dur = t_cx_def, t_y_bot_def, t_y_top_def, dur
                start_step = 0
                prev_bytes = _wait_until_settled(target, min_wait=0.35, max_wait=2.5)
                prev_fp = _content_fingerprint(prev_bytes)
                base_fp = prev_fp
                path = os.path.join(theme_dir, "screen.png")
                with open(path, "wb") as fh:
                    fh.write(prev_bytes)
                taken.append((path, theme, "default", target))
                last_image = os.path.relpath(path, out_dir)
                print(f"captured {path}")
                if hold_check:
                    sys.stdout.flush()
                    gate = _transient_gate(root, target, prev_bytes, src=src, allow_transient=allow_transient,
                                           shot_path=path, auto_hold=auto_hold, session=session, cfg=cfg,
                                           vm_base=vm_base)
                    if gate.get("bytes"):
                        prev_bytes = gate["bytes"]
                        prev_fp = _content_fingerprint(prev_bytes)
                        with open(path, "wb") as fh:
                            fh.write(prev_bytes)
                        print(f"re-captured {path} on the held screen")
                    if gate.get("status") == "paused":
                        paused_capture = True
                        print(f"{state_key}: every shot from here is taken with the isolate paused, "
                              "then resumed")
                swipes_done = swipes_to_unwind = 0

            reached_end, last_step = False, start_step
            for i in range(1, effective_steps + 1):
                step = start_step + i
                _slow_drag_down(t_cx, t_y_bot, t_y_top, t_dur, target)
                cur_bytes = shot()
                cur_fp = _content_fingerprint(cur_bytes)
                if cur_fp == prev_fp:
                    reached_end = True
                    print(f"{state_key} scroll {step}: reached end of page, stopping early")
                    break
                swipes_done += 1
                swipes_to_unwind += 1
                last_step = step
                spath = os.path.join(theme_dir, f"screen-scroll-{step}.png")
                with open(spath, "wb") as fh:
                    fh.write(cur_bytes)
                taken.append((spath, theme, f"scroll-{step}", target))
                last_image = os.path.relpath(spath, out_dir)
                print(f"captured {spath}")
                prev_fp = cur_fp

            if not reached_end and effective_steps > 0 and (last_step - start_step) >= effective_steps:
                _warn_scroll_cap(root, state_key, effective_steps, last_step)

            scroll_state[state_key] = {
                "mode": "approximate", "device": target, "screen_size": [w, h],
                "swipe": {"cx": t_cx, "y_bot": t_y_bot, "y_top": t_y_top, "duration_ms": t_dur},
                "last_step": last_step, "swipes_done": swipes_done,
                "offset_px": swipes_done * max(0, t_y_bot - t_y_top),
                "reached_end": reached_end, "last_image": last_image,
                "last_fingerprint": prev_fp, "updated": now(),
            }
            dump(state_path, scroll_state)
            for _ in range(swipes_to_unwind):
                adb(["shell", "input", "swipe", str(t_cx), str(t_y_top), str(t_cx), str(t_y_bot), "400"], target)
                time.sleep(0.45)

            if not resume and states:
                _capture_interactive_states(
                    states, target, theme, state_key, theme_dir, w, h, base_fp, taken,
                    current_locale=current_locale, shot=shot if paused_capture else None,
                )
            continue

        # Exact pixel-aligned non-overlapping capture (Pillow)
        from PIL import Image
        os.makedirs(cache_dir, exist_ok=True)
        tail_cache = os.path.join(cache_dir, f"{theme}-tail.png")
        full_cache = os.path.join(cache_dir, f"{theme}-body.png")

        if resume and prev_theme:
            sw = prev_theme.get("swipe", {})
            t_cx, t_y_bot, t_y_top, t_dur = sw.get("cx", t_cx_def), sw.get("y_bot", t_y_bot_def), sw.get("y_top", t_y_top_def), sw.get("duration_ms", dur)
            start_step = int(prev_theme.get("last_step", 0))
            prior_swipes = int(prev_theme.get("swipes_done", 0))
            last_fp = prev_theme.get("last_fingerprint", "")
            last_image = prev_theme.get("last_image", os.path.join(state_key, "screen.png"))
            header_h, footer_y = prev_theme.get("header_h"), prev_theme.get("footer_y")
            if header_h is not None and footer_y is not None:
                locked_bounds = (header_h, footer_y)
            total_content_px = int(prev_theme.get("total_content_px", 0))

            cur_bytes = _adb_screencap(target)
            cur_fp = _content_fingerprint(cur_bytes)
            replayed = 0
            if cur_fp != last_fp and prior_swipes > 0:
                print(f"{state_key}: restoring scroll position ({prior_swipes} swipes)...")
                for _ in range(prior_swipes):
                    _slow_drag_down(t_cx, t_y_bot, t_y_top, t_dur, target)
                    replayed += 1
                cur_bytes = _adb_screencap(target)
                cur_fp = _content_fingerprint(cur_bytes)
            prev_im = Image.open(io.BytesIO(cur_bytes)).convert("RGB")
            prev_fp, swipes_done, swipes_to_unwind = cur_fp, prior_swipes, replayed
            base_fp = None
            pending_strips = [Image.open(tail_cache).convert("RGB")] if os.path.exists(tail_cache) else []
            stitched_strips = [Image.open(full_cache).convert("RGB")] if (want_stitch and os.path.exists(full_cache)) else []
        else:
            t_cx, t_y_bot, t_y_top, t_dur = t_cx_def, t_y_bot_def, t_y_top_def, dur
            start_step = 0
            first_bytes = _wait_until_settled(target, min_wait=0.35, max_wait=2.5)
            prev_fp = _content_fingerprint(first_bytes)
            base_fp = prev_fp
            prev_im = Image.open(io.BytesIO(first_bytes)).convert("RGB")
            path = os.path.join(theme_dir, "screen.png")
            with open(path, "wb") as fh:
                fh.write(first_bytes)
            taken.append((path, theme, "default", target))
            last_image = os.path.relpath(path, out_dir)
            print(f"captured {path}")
            if hold_check:
                sys.stdout.flush()
                gate = _transient_gate(root, target, first_bytes, src=src, allow_transient=allow_transient,
                                       shot_path=path, auto_hold=auto_hold, session=session, cfg=cfg,
                                       vm_base=vm_base)
                if gate.get("bytes"):
                    first_bytes = gate["bytes"]
                    prev_im = Image.open(io.BytesIO(first_bytes)).convert("RGB")
                    prev_fp = _content_fingerprint(first_bytes)
                    with open(path, "wb") as fh:
                        fh.write(first_bytes)
                    print(f"re-captured {path} on the held screen")
                if gate.get("status") == "paused":
                    paused_capture = True
                    print(f"{state_key}: every shot from here is taken with the isolate paused, then resumed")
            swipes_done = swipes_to_unwind = total_content_px = 0
            header_h, footer_y = locked_bounds if locked_bounds else (None, None)
            pending_strips, stitched_strips = [], []
            if locked_bounds:
                total_content_px = footer_y - header_h
                if want_stitch:
                    stitched_strips.append(prev_im.crop((0, header_h, prev_im.size[0], footer_y)))

        im_w, im_h = prev_im.size
        first_im = prev_im
        header_im = prev_im.crop((0, 0, im_w, header_h)) if (header_h is not None and header_h > 0) else None
        footer_im = prev_im.crop((0, footer_y, im_w, im_h)) if (footer_y is not None and footer_y < im_h) else None
        reached_end, last_step, pages_emitted, raw_swipes = False, start_step, 0, 0
        max_raw_swipes = max(effective_steps * 3 + 2, 4) if effective_steps > 0 else 0
        new_body_buffer = _vstack(pending_strips) if pending_strips else None

        while pages_emitted < effective_steps and raw_swipes < max_raw_swipes:
            _slow_drag_down(t_cx, t_y_bot, t_y_top, t_dur, target)
            raw_swipes += 1
            cur_bytes = shot()
            cur_fp = _content_fingerprint(cur_bytes)
            if cur_fp == prev_fp:
                reached_end = True
                print(f"{state_key}: reached end of page after {swipes_done} swipe(s)")
                break

            curr_im = Image.open(io.BytesIO(cur_bytes)).convert("RGB")
            if not locked_bounds:
                det_h, det_f = _detect_static_chrome(prev_im, curr_im)
                if header_h is None:
                    header_h, footer_y = det_h, det_f
                    if not resume:
                        total_content_px = footer_y - header_h
                        if want_stitch:
                            stitched_strips.append(first_im.crop((0, header_h, im_w, footer_y)))
                else:
                    header_h = min(header_h, det_h)
                    footer_y = max(footer_y, det_f)

            vp_h = footer_y - header_h
            shift_px, mae = _find_scroll_shift(prev_im, curr_im, header_h, footer_y)
            if shift_px == 0:
                reached_end = True
                print(f"{state_key}: reached end of page (0px movement)")
                break

            swipes_done += 1
            swipes_to_unwind += 1

            if shift_px is None:
                print(f"{state_key}: overlap match uncertain (mae={mae:.1f}); saving raw fallback", file=sys.stderr)
                last_step += 1
                pages_emitted += 1
                spath = os.path.join(theme_dir, f"screen-scroll-{last_step}.png")
                with open(spath, "wb") as fh:
                    fh.write(cur_bytes)
                taken.append((spath, theme, f"scroll-{last_step}", target))
                last_image = os.path.relpath(spath, out_dir)
                print(f"captured {spath} (fallback)")
                if want_stitch:
                    stitched_strips.append(curr_im.crop((0, header_h, im_w, footer_y)))
                total_content_px += vp_h
                prev_im, prev_fp = curr_im, cur_fp
                continue

            new_strip = curr_im.crop((0, footer_y - shift_px, im_w, footer_y))
            total_content_px += shift_px
            if want_stitch:
                stitched_strips.append(new_strip)
            new_body_buffer = new_strip if new_body_buffer is None else _vstack([new_body_buffer, new_strip])
            header_im = curr_im.crop((0, 0, im_w, header_h)) if header_h > 0 else None
            footer_im = curr_im.crop((0, footer_y, im_w, im_h)) if footer_y < im_h else None

            while new_body_buffer is not None and new_body_buffer.size[1] >= vp_h and pages_emitted < effective_steps:
                page_body = new_body_buffer.crop((0, 0, im_w, vp_h))
                rem_h = new_body_buffer.size[1] - vp_h
                new_body_buffer = new_body_buffer.crop((0, vp_h, im_w, new_body_buffer.size[1])) if rem_h > 0 else None
                last_step += 1
                pages_emitted += 1
                spath = os.path.join(theme_dir, f"screen-scroll-{last_step}.png")
                _compose_page(header_im, page_body, footer_im).save(spath, optimize=True)
                taken.append((spath, theme, f"scroll-{last_step}", target))
                last_image = os.path.relpath(spath, out_dir)
                print(f"captured {spath} (exact, 0px overlap, shift={shift_px}px, mae={mae:.1f})")

            prev_im, prev_fp = curr_im, cur_fp

        if reached_end and new_body_buffer is not None and new_body_buffer.size[1] >= 24 and pages_emitted < effective_steps:
            if header_h is None:
                header_h, footer_y = int(im_h * 0.10), int(im_h * 0.90)
            header_im = header_im or (prev_im.crop((0, 0, im_w, header_h)) if header_h > 0 else None)
            footer_im = footer_im or (prev_im.crop((0, footer_y, im_w, im_h)) if footer_y < im_h else None)
            last_step += 1
            pages_emitted += 1
            spath = os.path.join(theme_dir, f"screen-scroll-{last_step}.png")
            _compose_page(header_im, new_body_buffer, footer_im).save(spath, optimize=True)
            taken.append((spath, theme, f"scroll-{last_step}", target))
            last_image = os.path.relpath(spath, out_dir)
            print(f"captured {spath} (exact final tail, {new_body_buffer.size[1]}px new content)")
            new_body_buffer = None

        if not reached_end and effective_steps > 0 and (pages_emitted >= effective_steps or raw_swipes >= max_raw_swipes):
            _warn_scroll_cap(root, state_key, effective_steps, last_step)

        if new_body_buffer is not None and not reached_end:
            new_body_buffer.save(tail_cache)
        elif os.path.exists(tail_cache):
            os.remove(tail_cache)

        if want_stitch:
            stitched_dir = os.path.join(root, "stitched", label)
            os.makedirs(stitched_dir, exist_ok=True)
            prefix = f"{dev_prefix}-" if dev_prefix else ""
            stitched_path = os.path.join(stitched_dir, f"{prefix}{theme}.png")
            if stitched_strips:
                full_body = _vstack(stitched_strips)
                full_body.save(full_cache)
                h_im = header_im or (prev_im.crop((0, 0, im_w, header_h)) if header_h else None)
                f_im = footer_im or (prev_im.crop((0, footer_y, im_w, im_h)) if (footer_y and footer_y < im_h) else None)
                _compose_page(h_im, full_body, f_im).save(stitched_path, optimize=True)
            else:
                prev_im.save(stitched_path, optimize=True)
            stitched_files.append(stitched_path)
            print(f"stitched {stitched_path} (local inspection only, excluded from reviewer)")

        scroll_state[state_key] = {
            "mode": "exact-pixel", "device": target, "screen_size": [im_w, im_h],
            "bounds_source": "semantics-xml" if locked_bounds else "pixel-diff",
            "swipe": {"cx": t_cx, "y_bot": t_y_bot, "y_top": t_y_top, "duration_ms": t_dur},
            "header_h": header_h, "footer_y": footer_y, "last_step": last_step,
            "swipes_done": swipes_done, "total_content_px": total_content_px,
            "offset_px": max(0, total_content_px - ((footer_y - header_h) if (header_h is not None and footer_y is not None) else 0)),
            "reached_end": reached_end, "last_image": last_image,
            "last_fingerprint": prev_fp, "updated": now(),
        }
        dump(state_path, scroll_state)

        for _ in range(swipes_to_unwind):
            adb(["shell", "input", "swipe", str(t_cx), str(t_y_top), str(t_cx), str(t_y_bot), "400"], target)
            time.sleep(0.45)

        if not resume and states:
            _capture_interactive_states(
                states, target, theme, state_key, theme_dir, im_w, im_h, base_fp, taken,
                current_locale=current_locale, shot=shot if paused_capture else None,
            )

    if used_vm_theme and vm_base:
        _vm_service_call_extension(vm_base, "ext.hillclimb.setTheme", {"mode": "light"})
    _cleanup_vm_forward(vm_local_port, target)
    adb(["shell", "cmd", "uimode", "night", "no"], target)


def _detect_duplicate_dark_theme(light_path, dark_path, threshold=0.985):
    """Compare the interior app area of light vs dark captures (0 tokens).

    Crops out OS status bar (top 10%), bottom nav bar (bottom 14%), and right-edge
    system handles (right 10%) so only the Flutter app surface is compared.
    Returns (is_duplicate: bool, similarity: float in [0.0, 1.0]).
    """
    if not (os.path.exists(light_path) and os.path.exists(dark_path)):
        return False, 0.0
    if _has_pillow():
        try:
            from PIL import Image, ImageChops
            with Image.open(light_path) as im_l, Image.open(dark_path) as im_d:
                im_l = im_l.convert("RGB")
                im_d = im_d.convert("RGB")
                if im_l.size != im_d.size:
                    im_d = im_d.resize(im_l.size)
                w, h = im_l.size
                box = (int(w * 0.05), int(h * 0.10), int(w * 0.90), int(h * 0.86))
                if box[2] > box[0] and box[3] > box[1]:
                    im_l = im_l.crop(box)
                    im_d = im_d.crop(box)
                im_l = im_l.resize((120, 200))
                im_d = im_d.resize((120, 200))
                diff = ImageChops.difference(im_l, im_d)
                hist = diff.histogram()
                total_vals = 120 * 200 * 3
                mean_diff = sum((i % 256) * c for i, c in enumerate(hist)) / max(1, total_vals)
                sim = max(0.0, min(1.0, 1.0 - (mean_diff / 255.0)))
                return sim >= threshold, sim
        except Exception:
            pass
    # Fallback without Pillow: compare content fingerprints
    with open(light_path, "rb") as fh_l, open(dark_path, "rb") as fh_d:
        same = _content_fingerprint(fh_l.read()) == _content_fingerprint(fh_d.read())
    return same, (1.0 if same else 0.0)


def cmd_shots(args):
    """Capture, then put the project back exactly as it was, even when the capture stops early."""
    session = _AutoHoldSession(args.run_dir)
    try:
        _capture_all(args, session)
    finally:
        if session.records:
            session.revert_all()
            print("auto-hold: the project is back as it was; run `hc reload` once so timed navigation "
                  "works normally again.")


# ---------- app storage state: a saved SharedPreferences snapshot, applied before a capture ----------

STORAGE_STATE_FILE = "storage_state.json"
PREFS_DIR = "shared_prefs"


def _adb_shell_stdin(parts, data, device=None):
    """`adb shell <parts...>` with stdin, for writing a prefs file back on the device."""
    cmd = ["adb"] + (["-s", device] if device else []) + ["shell"] + parts
    return subprocess.run(cmd, input=data.encode("utf-8"), capture_output=True)


def _foreground_package(device=None):
    """The package of the app on screen, so `run-as` has something to open."""
    out = adb(["shell", "dumpsys", "activity", "activities"], device).stdout.decode("utf-8", errors="ignore")
    match = re.search(r"mResumedActivity.*?u0 ([A-Za-z0-9_.]+)/", out)
    if not match:
        out = adb(["shell", "dumpsys", "window"], device).stdout.decode("utf-8", errors="ignore")
        match = re.search(r"mCurrentFocus=Window\{[0-9a-f]+ u0 ([A-Za-z0-9_.]+)/", out)
    return match.group(1) if match else ""


def _prefs_names(device, package):
    """The XML files this app keeps under shared_prefs/ (empty when run-as is refused)."""
    proc = adb(["shell", "run-as", package, "ls", PREFS_DIR], device)
    if proc.returncode != 0:
        return []
    names = []
    for line in proc.stdout.decode("utf-8", errors="ignore").split():
        name = line.strip()
        if name.endswith(".xml"):
            names.append(name)
    return sorted(names)


def _parse_prefs_xml(text):
    """{key: value} from a SharedPreferences XML file, keeping the value's own type."""
    root = ElementTree.fromstring(text)
    out = {}
    for child in root:
        name = child.get("name")
        if not name:
            continue
        tag = child.tag
        if tag == "string":
            out[name] = child.text or ""
        elif tag == "boolean":
            out[name] = (child.get("value") or "").lower() == "true"
        elif tag == "int":
            out[name] = int(child.get("value") or 0)
        elif tag == "long":
            out[name] = int(child.get("value") or 0)
        elif tag == "float":
            out[name] = float(child.get("value") or 0.0)
        elif tag == "set":
            out[name] = [item.text or "" for item in child if item.tag == "string"]
    return out


def _prefs_xml(prefs):
    """A SharedPreferences XML file from {key: value}, typing each entry from its JSON value."""
    def esc(value):
        return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace('"', "&quot;"))

    lines = ['<?xml version=\'1.0\' encoding=\'utf-8\' standalone=\'yes\' ?>', "<map>"]
    for key, value in prefs.items():
        name = esc(key)
        if isinstance(value, bool):
            lines.append(f'    <boolean name="{name}" value="{str(value).lower()}" />')
        elif isinstance(value, int):
            lines.append(f'    <int name="{name}" value="{value}" />')
        elif isinstance(value, float):
            lines.append(f'    <float name="{name}" value="{value}" />')
        elif isinstance(value, (list, tuple)):
            lines.append(f'    <set name="{name}">')
            for item in value:
                lines.append(f"        <string>{esc(item)}</string>")
            lines.append("    </set>")
        else:
            lines.append(f'    <string name="{name}">{esc(value)}</string>')
    lines.append("</map>")
    return "\n".join(lines) + "\n"


def _storage_state_path(root, given=None):
    return given or os.path.join(root, STORAGE_STATE_FILE)


def _save_storage_state(root, device=None, package=None, to_path=None):
    """Read the app's shared_prefs off the device into one JSON file."""
    package = package or _foreground_package(device)
    if not package:
        return False, "could not tell which app is on screen; pass --package <com.example.app>", None
    names = _prefs_names(device, package)
    if not names:
        return False, (f"`run-as {package} ls {PREFS_DIR}` failed or found nothing. That needs a debuggable "
                       "build (flutter run / debug APK); a release build cannot be read."), None
    prefs = {}
    for name in names:
        proc = adb(["shell", "run-as", package, "cat", f"{PREFS_DIR}/{name}"], device)
        if proc.returncode != 0:
            continue
        try:
            prefs.update(_parse_prefs_xml(proc.stdout.decode("utf-8", errors="ignore")))
        except ElementTree.ParseError:
            continue
    out_path = _storage_state_path(root, to_path)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    dump(out_path, {"package": package, "prefs": prefs})
    return True, f"{len(prefs)} key(s) from {package} -> {out_path}", out_path


def _apply_storage_state(root, device=None, from_path=None, restart=False):
    """Write a saved snapshot back into the app's shared_prefs, so the run starts in that state."""
    path = _storage_state_path(root, from_path)
    state = load(path, {})
    if not isinstance(state, dict) or "prefs" not in state:
        return False, f"no usable storage state at {path}"
    package = state.get("package") or _foreground_package(device)
    if not package:
        return False, "the snapshot names no package and the app on screen is unknown"
    prefs = state.get("prefs") or {}
    if not prefs:
        return False, f"the snapshot at {path} has no keys"
    # Flutter keeps one file; anything else already there is left alone.
    target = "FlutterSharedPreferences.xml"
    for name in _prefs_names(device, package):
        if name == target:
            break
    xml = _prefs_xml(prefs)
    proc = _adb_shell_stdin(["run-as", package, "sh", "-c", f"cat > {PREFS_DIR}/{target}"], xml, device)
    if proc.returncode != 0:
        detail = (proc.stderr or b"").decode("utf-8", errors="ignore").strip()
        return False, (f"could not write {PREFS_DIR}/{target} for {package}: {detail or 'run-as refused'}. "
                       "That needs a debuggable build.")
    detail = f"{len(prefs)} key(s) written to {package}/{PREFS_DIR}/{target}"
    if restart:
        adb(["shell", "am", "force-stop", package], device)
        started = adb(["shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1"], device)
        detail += "; restarted the app" if started.returncode == 0 else "; force-stopped (start it again yourself)"
    return True, detail


def cmd_storage(args):
    """Save or apply the app's SharedPreferences snapshot."""
    root = args.run_dir
    device = _target_device(args)
    if args.action == "save":
        ok, detail, path = _save_storage_state(root, device, getattr(args, "package", None), getattr(args, "to", None))
    else:
        ok, detail = _apply_storage_state(root, device, getattr(args, "from_path", None),
                                          bool(getattr(args, "restart", False)))
    print(f"storage: {detail}")
    if not ok:
        sys.exit(1)


def _target_device(args):
    """The one device these flags point at (--emu / --device), or None for the only attached one."""
    devices = _adb_devices()
    if getattr(args, "emu", False):
        return next((d for d in devices if d.startswith("emulator-")), None)
    if getattr(args, "device", False):
        return next((d for d in devices if not d.startswith("emulator-")), None)
    return devices[0] if len(devices) == 1 else None


def _capture_all(args, session):
    root, label = args.run_dir, args.label
    if not shutil.which("adb"):
        die("adb not found. Add platform-tools to PATH, or use `flutter screenshot` (see references/capture.md).")
    devices = _adb_devices()
    if not devices:
        die("no device/emulator authorised. Run `adb devices` and accept the prompt on the phone.")

    if args.both:
        if len(devices) < 2:
            die(f"--both needs two devices, found: {devices or 'none'}")
        targets = devices[:2]
    elif args.emu:
        t = next((d for d in devices if d.startswith("emulator-")), None)
        if not t:
            die("no emulator attached")
        targets = [t]
    elif args.device:
        t = next((d for d in devices if not d.startswith("emulator-")), None)
        if not t:
            die("no physical device attached")
        targets = [t]
    else:
        if len(devices) > 1:
            die(f"multiple devices attached ({', '.join(devices)}); pass --emu, --device, or --both")
        targets = [devices[0]]

    cfg = config_for(root) if os.path.exists(os.path.join(root, "config.json")) else {}
    themes = parse_themes(getattr(args, "themes", None), cfg)
    locales = parse_locales(getattr(args, "locales", None), cfg)
    states = cfg.get("states") or []
    out_dir = os.path.join(root, "shots", label)
    os.makedirs(out_dir, exist_ok=True)

    src = getattr(args, "src", None)
    hold_check = not getattr(args, "no_hold_check", False)
    allow_transient = bool(getattr(args, "allow_transient", False))
    auto_hold = not getattr(args, "no_auto_hold", False)
    scroll_mode, scroll_steps = _parse_scroll_arg(getattr(args, "scroll", "auto"))
    resume = bool(getattr(args, "resume", False))
    want_stitch = bool(getattr(args, "stitch", False))
    state_path = os.path.join(out_dir, "scroll_state.json")
    scroll_state = load(state_path, {}) if resume else {}
    if resume and not scroll_state:
        die(f"no saved scroll state in {state_path}; capture without --resume first")
    if resume and scroll_steps <= 0:
        scroll_mode, scroll_steps = "fixed", 1

    want_scroll = (scroll_mode == "auto") or (scroll_steps > 0) or resume or want_stitch
    use_exact = want_scroll and _has_pillow()
    if want_scroll and not use_exact:
        print(
            "APPROXIMATE_SCROLL: Pillow is not installed, so this scroll capture is APPROXIMATE - pages are "
            "sliced at fixed offsets, so they may overlap or leave a gap between pages, and the exact "
            "0px-overlap stitch is off. Install it with `pip install Pillow` for exact pages; the rest of "
            "the climb (screenshots, prompts, tally) works without it.",
            file=sys.stderr,
        )

    manifest_path = os.path.join(out_dir, "manifest.json")
    existing_manifest = load(manifest_path, {}) if resume else {}
    taken = [(os.path.join(out_dir, img["file"]), img.get("theme", ""), img.get("state", ""), img.get("device", ""))
             for img in existing_manifest.get("images", [])]
    stitched_files = []

    if getattr(args, "probe", False) or cfg.get("probe"):
        _probe_before_capture(root, label, cfg)

    capture_prefixes = []
    motion_mode = getattr(args, "motion", None) or cfg.get("motion") or "off"
    storage_state = getattr(args, "storage_state", None) or cfg.get("storage_state") or ""
    for dev in targets:
        if storage_state:
            ok, detail = _apply_storage_state(root, dev, storage_state)
            print(f"storage: {detail}" if ok else f"storage: {detail} (capturing anyway)", file=sys.stdout if ok else sys.stderr)
        _capture_motion(root, label, dev, motion_mode, cfg)
        base_prefix = ("emu" if dev.startswith("emulator-") else "device") if len(targets) > 1 else ""
        if len(targets) > 1 and base_prefix == "emu" and sum(1 for d in targets if d.startswith("emulator-")) > 1:
            base_prefix = dev.replace(":", "_")
        elif len(targets) > 1 and base_prefix == "device" and sum(1 for d in targets if not d.startswith("emulator-")) > 1:
            base_prefix = dev.replace(":", "_")

        if locales:
            vm_base, vm_port = _discover_vm_service(dev)
            switched_any = False
            for loc in locales:
                if _switch_app_locale(dev, loc, vm_base=vm_base) == "vm-extension":
                    switched_any = True
                    loc_prefix = f"{base_prefix}-{loc}" if base_prefix else loc
                    print(f"{loc_prefix}: switched locale in-app via ext.hillclimb.setLocale ({loc})")
                    capture_prefixes.append((dev, loc_prefix))
                    _capture_for_device(
                        root, label, dev, loc_prefix, themes, scroll_mode, scroll_steps, resume, want_stitch,
                        use_exact, out_dir, scroll_state, state_path, taken, stitched_files, states=states,
                        current_locale=loc, src=src, hold_check=hold_check, allow_transient=allow_transient,
                        auto_hold=auto_hold, session=session, cfg=cfg,
                    )
                else:
                    print(
                        f"WARNING: locale '{loc}' skipped — `ext.hillclimb.setLocale` not registered in running app "
                        f"(register it in kDebugMode to capture multi-locale screenshots automatically).",
                        file=sys.stderr,
                    )
                    if not switched_any:
                        # Fall back once to capturing the current app locale so capture never fails
                        capture_prefixes.append((dev, base_prefix))
                        _capture_for_device(
                            root, label, dev, base_prefix, themes, scroll_mode, scroll_steps, resume, want_stitch,
                            use_exact, out_dir, scroll_state, state_path, taken, stitched_files, states=states,
                            auto_hold=auto_hold, session=session, cfg=cfg,
                        )
                    break
            if switched_any and vm_base:
                _vm_service_call_extension(vm_base, "ext.hillclimb.setLocale", {"code": locales[0]})
            _cleanup_vm_forward(vm_port, dev)
        else:
            capture_prefixes.append((dev, base_prefix))
            _capture_for_device(
                root, label, dev, base_prefix, themes, scroll_mode, scroll_steps, resume, want_stitch,
                use_exact, out_dir, scroll_state, state_path, taken, stitched_files, states=states,
                src=src, hold_check=hold_check, allow_transient=allow_transient,
                auto_hold=auto_hold, session=session, cfg=cfg,
            )

    # 0-token fake-dark-mode detection: if app ignores system uimode, drop duplicate dark captures
    if "light" in themes and "dark" in themes and not getattr(args, "keep_duplicate_dark", False):
        keep_taken = []
        dup_dirs = set()
        for dev, dev_prefix in capture_prefixes:
            l_base = os.path.join(out_dir, dev_prefix, "light", "screen.png") if dev_prefix else os.path.join(out_dir, "light", "screen.png")
            d_base = os.path.join(out_dir, dev_prefix, "dark", "screen.png") if dev_prefix else os.path.join(out_dir, "dark", "screen.png")
            is_dup, sim = _detect_duplicate_dark_theme(l_base, d_base)
            if is_dup:
                d_dir = os.path.dirname(d_base)
                dup_dirs.add(os.path.normpath(d_dir))
                print(
                    f"WARNING: dark theme did not change the app UI ({sim * 100:.1f}% identical to light) — "
                    f"app likely ignores system `uimode`. Dropping duplicate dark capture(s) to save reviewer tokens "
                    f"(register `ext.hillclimb.setTheme` in kDebugMode for in-app switching, or pass --keep-duplicate-dark).",
                    file=sys.stderr,
                )
                if os.path.isdir(d_dir):
                    shutil.rmtree(d_dir, ignore_errors=True)
        if dup_dirs:
            for item in taken:
                if item[1] == "dark" and os.path.normpath(os.path.dirname(item[0])) in dup_dirs:
                    continue
                keep_taken.append(item)
            taken = keep_taken
            if len(dup_dirs) == len(capture_prefixes):
                themes = [t for t in themes if t != "dark"]

    manifest = {
        "label": label,
        "when": now(),
        "devices": targets,
        "themes": themes,
        "states": [s.get("name") for s in states],
        "theme_note": "theme toggled with `adb shell cmd uimode night`; ignore if the app hard-codes its theme",
        "scroll_state": "scroll_state.json",
        "images": [{"file": os.path.relpath(pth, out_dir), "theme": th, "state": st, "device": dv}
                   for pth, th, st, dv in taken],
    }
    if stitched_files:
        manifest["stitched_local_only"] = [os.path.relpath(p, root) for p in stitched_files]
    dump(manifest_path, manifest)


def cmd_size(args):
    from PIL import Image
    path, max_side = args.image, args.max_side
    im = Image.open(path)
    w, h = im.size
    scale = max_side / max(w, h)
    if scale < 1:
        im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    out = path.rsplit(".", 1)[0] + f"@{max(im.size)}.png"
    im.save(out, optimize=True)
    print(f"{path} {w}x{h} -> {out} {im.size[0]}x{im.size[1]}")


# ---------- blind mapping, picks, position-bias watch ----------

def round_number(label):
    m = re.match(r"(\d+)", str(label))
    return int(m.group(1)) if m else None


def mapping_for(label):
    """Odd rounds stage the new capture as A; even rounds stage it as B. Kept is the other folder."""
    n = round_number(label)
    if n is not None and n % 2 == 0:
        return {"A": "kept", "B": "new"}
    return {"A": "new", "B": "kept"}


def picks_path(root):
    return os.path.join(root, "picks.json")


def record_pick(root, label, letter):
    picks = load(picks_path(root), {}) or {}
    picks[str(label)] = letter
    dump(picks_path(root), picks)


def _pick_order(label):
    n = round_number(label)
    return (0, n, str(label)) if n is not None else (1, 0, str(label))


def bias_warning(root):
    """Zero-token bias watch: 3 decided rounds picking the same folder A/B."""
    picks = load(picks_path(root), {}) or {}
    ordered = [picks[k] for k in sorted(picks, key=_pick_order)]
    if len(ordered) >= 3 and len(set(ordered[-3:])) == 1 and ordered[-1] in ("A", "B"):
        return (f"\u26a0\ufe0f possible position bias (3 consecutive picks of folder "
                f"{ordered[-1]}) \u2014 consider a fresh reviewer session")
    return None


# ---------- brief (blind A/B + delta token filter with base theme context + auto upload resize + clipboard) ----------

def _file_content_fingerprint(path):
    with open(path, "rb") as fh:
        return _content_fingerprint(fh.read())


def _select_delta_rels(kept_dir, new_dir, keep_base=True):
    """Return (selected_rels, total_count, changed_count, base_ctx_count, skipped_count).

    When `keep_base=True` and only secondary state(s) changed in a theme, also includes that theme's
    base `screen.png` so the LLM judge can still verify overall theme and typography consistency.
    """
    new_map = {rel.replace("\\", "/"): full for rel, full in _collect_images(new_dir)}
    old_map = {rel.replace("\\", "/"): full for rel, full in _collect_images(kept_dir)}
    all_rels = sorted(new_map.keys())
    if len(all_rels) <= 1 or not old_map:
        return all_rels, len(all_rels), len(all_rels), 0, 0

    changed = []
    for rel in all_rels:
        if rel not in old_map:
            changed.append(rel)
        elif _file_content_fingerprint(new_map[rel]) != _file_content_fingerprint(old_map[rel]):
            changed.append(rel)

    if 0 < len(changed) < len(all_rels):
        base_ctx = []
        if keep_base:
            changed_set = set(changed)
            for rel in changed:
                parent = rel.rsplit("/", 1)[0] if "/" in rel else ""
                base_rel = f"{parent}/screen.png" if parent else "screen.png"
                if base_rel in new_map and base_rel not in changed_set and base_rel not in base_ctx:
                    base_ctx.append(base_rel)
        selected = sorted(set(changed) | set(base_ctx))
        skipped = len(all_rels) - len(selected)
        if skipped > 0:
            return selected, len(all_rels), len(changed), len(base_ctx), skipped
    return all_rels, len(all_rels), len(changed), 0, 0


def cmd_brief(args):
    root, label = args.run_dir, args.label
    cfg = config_for(root)
    no_clip = bool(getattr(args, "no_clip", False))
    all_states = bool(getattr(args, "all_states", False))
    strict_delta = bool(getattr(args, "strict_delta", False))
    themes = cfg.get("themes") or list(DEFAULT_THEMES)
    upload_root = os.path.join(root, "upload", label)

    if args.compare:
        previous = load(os.path.join(rd(root, args.compare), "verdict.json"))
        criteria = (previous or {}).get("criteria") or cfg.get("criteria") or []
        if not criteria:
            die(f"round {args.compare} has no verdict.json and config has no criteria")

        os.makedirs(rd(root, label), exist_ok=True)
        map_path = os.path.join(rd(root, label), "mapping.json")
        mapping = load(map_path)
        if not mapping:
            mapping = mapping_for(label)
            dump(map_path, mapping)

        kept_shots = os.path.join(root, "shots", args.compare)
        new_shots = os.path.join(root, "shots", label)
        only_rels = None
        skipped_count = 0
        changed_count = 0
        base_ctx_count = 0
        total_count = len(_collect_images(new_shots))
        if not all_states:
            selected_rels, total_count, changed_count, base_ctx_count, skipped_count = _select_delta_rels(
                kept_shots, new_shots, keep_base=not strict_delta,
            )
            if skipped_count > 0:
                only_rels = selected_rels

        src_for = {"kept": kept_shots, "new": new_shots}
        dir_a = os.path.join(upload_root, "A")
        dir_b = os.path.join(upload_root, "B")
        _prepare_upload_dir(src_for[mapping["A"]], dir_a, only_rels=only_rels)
        _prepare_upload_dir(src_for[mapping["B"]], dir_b, only_rels=only_rels)

        mapping_meta = dict(mapping)
        mapping_meta["staged_count"] = total_count - skipped_count
        mapping_meta["changed_count"] = changed_count if skipped_count > 0 else total_count
        mapping_meta["base_context_count"] = base_ctx_count
        mapping_meta["skipped_unchanged"] = skipped_count
        dump(map_path, mapping_meta)

        template = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "compare.md"), encoding="utf-8").read()
        out = os.path.join(rd(root, label), "prompt-compare.md")
        body = (template
                .replace("{{SCREEN}}", cfg.get("screen", "the screen"))
                .replace("{{CRITERIA}}", "\n".join(f"- **{c}**" for c in criteria))
                .replace("{{SETTLED}}", format_settled(cfg)))
        open(out, "w", encoding="utf-8").write(body)
        copied = False if no_clip else _clip_copy(body)
        print(f"prompt   : {out}" + ("  [copied to clipboard]" if copied else ""))
        if skipped_count > 0:
            ctx_note = f" + {base_ctx_count} base context" if base_ctx_count else ""
            print(f"delta    : staged {total_count - skipped_count}/{total_count} capture(s) "
                  f"({changed_count} changed{ctx_note}; skipped {skipped_count} unchanged; "
                  f"pass --strict-delta or --all-states to override)")
        print(f"folder A : {os.path.abspath(dir_a)}/   (blind, sides alternated per round, resized <=1100px)")
        print(f"folder B : {os.path.abspath(dir_b)}/   (blind, sides alternated per round, resized <=1100px)")
        print(f"then     : {nxt('finish', root, f'{label} --compare --clip')}")
    else:
        template = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "score.md"), encoding="utf-8").read()
        os.makedirs(rd(root, label), exist_ok=True)
        if cfg.get("missing") or not cfg.get("criteria"):
            print("WARNING: no criteria on record, so the rubric in this prompt is empty.", file=sys.stderr)
        src_label = getattr(args, "shots_label", None) or label
        _prepare_upload_dir(os.path.join(root, "shots", src_label), upload_root)
        out = os.path.join(rd(root, label), "prompt.md")
        body = (template
                .replace("{{SCREEN}}", cfg.get("screen", "the screen"))
                .replace("{{PRODUCT}}", cfg.get("product", "(describe the app in one line here)"))
                .replace("{{THEMES}}", ", ".join(themes))
                .replace("{{CRITERIA}}", "\n".join(f"- **{c}**: " for c in cfg.get("criteria", [])) or "(three to five criteria)")
                .replace("{{SETTLED}}", format_settled(cfg)))
        open(out, "w", encoding="utf-8").write(body)
        copied = False if no_clip else _clip_copy(body)
        print(f"prompt : {out}" + ("  [copied to clipboard]" if copied else ""))
        print(f"attach : all images in {os.path.abspath(upload_root)}/  (resized <=1100px)")
        print(f"then   : {nxt('finish', root, f'{label} --clip')}")


# ---------- optional --api reviewer (stdlib only) ----------

# Model families, so the script can refuse a judge that shares the builder's model.
ORCH_FAMILY = {
    "gemini": "google", "antigravity": "google", "agy": "google",
    "openai": "openai", "codex": "openai", "chatgpt": "openai",
    "claude": "anthropic", "claude-code": "anthropic", "opus": "anthropic", "sonnet": "anthropic",
}


def _call_vision_api(provider, prompt_text, image_entries, model=None, api_url=None):
    """Call Gemini or OpenAI-compatible Vision API using stdlib urllib only.

    image_entries: list of (label_text, file_path)
    """
    provider = provider.lower()
    orch = os.environ.get("HILLCLIMB_ORCHESTRATOR", "").strip().lower()
    if orch and ORCH_FAMILY.get(orch) == ORCH_FAMILY.get(provider):
        die(f"--api {provider} refused: HILLCLIMB_ORCHESTRATOR={orch} means the judge would share "
            "the builder's model family, which is the bias this skill exists to prevent. "
            "Pick a judge from a different maker, or unset HILLCLIMB_ORCHESTRATOR if that is wrong.")
    if provider == "gemini" and not orch:
        print("note: --api gemini - if the orchestrator agent is Gemini (e.g. Antigravity), this judge "
              "shares the builder's model; prefer --api openai/openrouter, or set "
              "HILLCLIMB_ORCHESTRATOR=gemini to make the script enforce it.")
    if provider == "gemini":
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            die("GEMINI_API_KEY environment variable is not set")
        mdl = model or os.environ.get("HILLCLIMB_API_MODEL", "gemini-2.5-flash")
        url = api_url or f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key}"
        parts = [{"text": prompt_text}]
        for tag, path in image_entries:
            if tag:
                parts.append({"text": f"[Image: {tag}]"})
            with open(path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            mime = "image/jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "image/png"
            parts.append({"inline_data": {"mime_type": mime, "data": b64}})
        payload = {"contents": [{"parts": parts}]}
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
        except Exception as exc:
            die(f"Gemini API call failed: {exc}")

    elif provider in ("openai", "openrouter"):
        key = os.environ.get("OPENROUTER_API_KEY") if provider == "openrouter" else (
            os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
        )
        if not key:
            die("set OPENAI_API_KEY or OPENROUTER_API_KEY to use --api openai/openrouter")
        default_url = ("https://openrouter.ai/api/v1/chat/completions"
                       if (provider == "openrouter" or not os.environ.get("OPENAI_API_KEY"))
                       else "https://api.openai.com/v1/chat/completions")
        url = api_url or os.environ.get("HILLCLIMB_API_URL", default_url)
        mdl = model or os.environ.get("HILLCLIMB_API_MODEL", "gpt-4o-mini")
        content = [{"type": "text", "text": prompt_text}]
        for tag, path in image_entries:
            if tag:
                content.append({"type": "text", "text": f"[Image: {tag}]"})
            with open(path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            mime = "image/jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "image/png"
            content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
        payload = {"model": mdl, "messages": [{"role": "user", "content": content}]}
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
                                     method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except Exception as exc:
            die(f"Vision API call failed: {exc}")
    else:
        die(f"unknown --api provider '{provider}'; use gemini, openai, or openrouter")


# ---------- save / diff ----------

def _detect_api_providers():
    """[(provider, env_var)] for every vision-API key present in the environment, in a fixed order."""
    found = []
    for provider, env_var in (
        ("gemini", "GEMINI_API_KEY"),
        ("openai", "OPENAI_API_KEY"),
        ("openrouter", "OPENROUTER_API_KEY"),
    ):
        if (os.environ.get(env_var) or "").strip():
            found.append((provider, env_var))
    return found


def _resolve_api_provider(explicit):
    """Provider for reviewer_mode=api: --api wins, else whichever API key is in the environment.

    reviewer_mode=api must never degrade into a mode that silently does nothing: with no key and no
    --api it stops with an actionable message instead of printing the manual paste instructions.
    """
    if explicit:
        return explicit
    detected = _detect_api_providers()
    if not detected:
        die("reviewer_mode=api needs a vision API key: set GEMINI_API_KEY, OPENAI_API_KEY or "
            "OPENROUTER_API_KEY, pass --api gemini|openai|openrouter, or switch to "
            "--reviewer-mode manual|subagent. Nothing was captured or judged.")
    provider, env_var = detected[0]
    if len(detected) > 1:
        others = ", ".join(name for _, name in detected)
        print(f"reviewer_mode api: several keys are set ({others}); using {provider} ({env_var}). "
              "Pass --api to pick another.")
    else:
        print(f"reviewer_mode api: using {provider} ({env_var}).")
    return provider


def extract_json(text):
    blocks = re.findall(r"```json\s*(.*?)```", text, re.S) or re.findall(r"```\s*(\{.*?\})\s*```", text, re.S)
    candidate = blocks[-1] if blocks else text
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        start, end = candidate.find("{"), candidate.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(candidate[start:end + 1])
            except json.JSONDecodeError:
                pass
    return None


def validate_scores(doc, criteria):
    problems = []
    scores = doc.get("scores") or {}
    if "overall" not in scores:
        problems.append("no overall score in scores")
    for name in criteria:
        if name not in scores:
            problems.append(f"missing criterion score: {name}")
    for name, value in scores.items():
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 10:
            problems.append(f'score "{name}" is not a whole number 0-10: {value!r}')
    for finding in doc.get("findings") or []:
        if not finding.get("evidence"):
            problems.append("a finding has no evidence")
    return problems


def cmd_save(args):
    root, label = args.run_dir, args.label
    if getattr(args, "clip", False):
        text = _clip_paste()
    elif args.reply and args.reply != "-":
        text = open(args.reply, encoding="utf-8").read()
    else:
        text = sys.stdin.read()

    fname = "reply-compare.txt" if args.compare else "reply.txt"
    raw = os.path.join(rd(root, label), fname)
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    open(raw, "w", encoding="utf-8").write(text)
    doc = extract_json(text)
    if doc is None:
        vfile = "compare-verdict.json" if args.compare else "verdict.json"
        dump(os.path.join(rd(root, label), vfile),
             {"complete": False, "reason": "no parseable JSON block in the reply", "saved": now()})
        print("PENDING: the reply had no JSON block. Ask for the template's Output block verbatim.")
        sys.exit(PENDING)
    cfg = config_for(root)
    if args.compare:
        previous = load(os.path.join(rd(root, args.compare), "verdict.json"))
        criteria = (previous or {}).get("criteria") or cfg.get("criteria") or []
        if not criteria:
            die(f"round {args.compare} is not complete and config has no criteria; cannot compare")
        better = doc.get("better") or {}
        problems = [f"missing {k}" for k in criteria + ["overall"] if k not in better]
        bad = {k: v for k, v in better.items() if v not in ("A", "B", "same")}
        if bad:
            problems.append(f"labels must be A, B or same: {bad}")
        if problems:
            dump(os.path.join(rd(root, label), "compare-verdict.json"),
                 {"complete": False, "reason": "; ".join(problems), "saved": now()})
            print("PENDING: " + "; ".join(problems))
            sys.exit(PENDING)
        regressions = doc.get("regressions") or []
        bad_reg = [r for r in regressions
                   if not isinstance(r, dict)
                   or r.get("worse_in") not in ("A", "B")
                   or not str(r.get("evidence") or "").strip()
                   or not str(r.get("what") or "").strip()]
        if bad_reg:
            dump(os.path.join(rd(root, label), "compare-verdict.json"),
                 {"complete": False, "reason": "regression missing evidence", "saved": now()})
            print("PENDING: regression missing evidence \u2014 re-ask with the same images")
            sys.exit(PENDING)
        mapping = load(os.path.join(rd(root, label), "mapping.json")) or {"A": "kept", "B": "new"}
        side = mapping["A"] if better["overall"] == "A" else mapping["B"] if better["overall"] == "B" else "same"
        verdict = {
            "complete": True, "kind": "compare", "against": args.compare,
            "criteria": criteria, "better": better, "better_overall": side,
            "mapping": mapping, "why": doc.get("why", ""), "regressions": regressions,
            "saved": now(),
        }
        dump(os.path.join(rd(root, label), "compare-verdict.json"), verdict)
        record_pick(root, label, better["overall"])
        print(f"blind pick: {side} (A was {mapping['A']}, B was {mapping['B']})")
        if doc.get("regressions"):
            for r in doc["regressions"]:
                print(f"  regression in {r.get('worse_in')}: {r.get('evidence')} - {r.get('what')}")
        return
    criteria = cfg.get("criteria") or [k for k in (doc.get("scores") or {}) if k != "overall"]
    problems = validate_scores(doc, criteria)
    if problems:
        dump(os.path.join(rd(root, label), "verdict.json"),
             {"complete": False, "reason": "; ".join(problems), "saved": now()})
        print("PENDING: " + "; ".join(problems))
        sys.exit(PENDING)
    verdict = {
        "complete": True, "kind": "score", "criteria": criteria,
        "scores": doc["scores"], "verdict": doc.get("verdict", ""),
        "findings": doc.get("findings", []), "strengths": doc.get("strengths", []),
        "saved": now(),
    }
    dump(os.path.join(rd(root, label), "verdict.json"), verdict)
    high = [f for f in verdict["findings"] if f.get("severity") == "high"]
    table = ", ".join(f"{k} {v}" for k, v in verdict["scores"].items())
    print(f"round {label}: {table} | {len(verdict['findings'])} findings ({len(high)} high)")
    if verdict["verdict"]:
        print(f'  "{verdict["verdict"]}"')


def complete(root, label, kind="score"):
    name = "verdict.json" if kind == "score" else "compare-verdict.json"
    v = load(os.path.join(rd(root, label), name))
    if not v or not v.get("complete"):
        return None
    return v


def cmd_diff(args):
    root = args.run_dir
    compare = complete(root, args.new, "compare")
    if not compare:
        die(f"round {args.new} has no finished blind comparison: decision pending", PENDING)
    better = compare.get("better") or {}
    mapping = compare.get("mapping") or {"A": "new", "B": "kept"}
    new_letter = "A" if mapping.get("A") == "new" else "B"
    pick = better.get("overall")
    regressions = compare.get("regressions") or []
    for r in regressions:
        print(f"regression worse in {r.get('worse_in')}: {r.get('evidence')} - {r.get('what')}")
    blocking = [r for r in regressions if r.get("worse_in") == new_letter]
    print(f"blind pick: {pick} (the new capture is folder {new_letter})")

    # A contested round gets one skeptic pass; every other outcome decides now.
    if pick == "same":
        _skeptic_next(root, args.new, "same", None)
        return
    if pick == new_letter and len(blocking) == 1:
        r = blocking[0]
        _skeptic_next(root, args.new, "single-regression",
                      f"{r.get('worse_in')}: {r.get('evidence')} - {r.get('what')}")
        return
    if pick == new_letter and not blocking:
        print("PASS: reviewer picked the new capture and named no regression in it -> keep")
        return
    if blocking:
        print(f"FAIL: a named regression is in the new capture ({new_letter}) -> revert")
    else:
        print("FAIL: reviewer picked the kept capture -> revert")
    sys.exit(1)


def _skeptic_next(root, label, case, regression_text):
    """Write the skeptic brief and print the one follow-up command."""
    template = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "skeptic.md"),
                    encoding="utf-8").read()
    cfg = config_for(root)
    if case == "same":
        question = ("You compared these captures of the same screen and called them equivalent. "
                    "Look harder: is there a concrete difference that matters to a real user? "
                    "Name it with evidence, or reply `nothing concrete` (leave `confirmed` empty).")
    else:
        question = ("You named one regression in the newer capture: " + (regression_text or "") +
                    ". Confirm it with evidence, or retract it and say precisely why.")
    body = (template.replace("{{SCREEN}}", cfg.get("screen", "the screen"))
            .replace("{{QUESTION}}", question))
    out = os.path.join(rd(root, label), "skeptic-prompt.md")
    open(out, "w", encoding="utf-8").write(body)
    compare = load(os.path.join(rd(root, label), "compare-verdict.json")) or {}
    compare["skeptic_pending"] = True
    dump(os.path.join(rd(root, label), "compare-verdict.json"), compare)
    print(f"skeptic prompt: {out}")
    for folder in ("A", "B"):
        print(f"folder {folder} : {os.path.abspath(os.path.join(root, 'upload', label, folder))}/")
    print(f"then: {nxt('finish', root, f'{label} --skeptic reply-{label}s.txt')}")


def cmd_skeptic(root, label, reply_path):
    compare = complete(root, label, "compare")
    if not compare:
        die(f"round {label} has no finished blind comparison to follow up", PENDING)
    better = compare.get("better") or {}
    pick = better.get("overall")
    case = "same" if pick == "same" else "single-regression"

    text = _clip_paste() if reply_path == "__CLIP__" else open(reply_path, encoding="utf-8").read()
    open(os.path.join(rd(root, label), "skeptic-reply.txt"), "w", encoding="utf-8").write(text)
    doc = extract_json(text)
    if doc is None:
        dump(os.path.join(rd(root, label), "skeptic-verdict.json"),
             {"complete": False, "reason": "no parseable JSON block in the skeptic reply", "saved": now()})
        print("PENDING: the skeptic reply had no JSON block. Ask for the template's Output block verbatim.")
        sys.exit(PENDING)
    confirmed = [c for c in (doc.get("confirmed") or []) if isinstance(c, dict)]
    retracted = [r for r in (doc.get("retracted") or []) if isinstance(r, dict)]
    bad = ([c for c in confirmed if not str(c.get("evidence") or "").strip() or not str(c.get("what") or "").strip()]
           + [r for r in retracted if not str(r.get("evidence") or "").strip() or not str(r.get("why") or "").strip()])
    if bad:
        dump(os.path.join(rd(root, label), "skeptic-verdict.json"),
             {"complete": False, "reason": "skeptic evidence missing", "saved": now()})
        print("PENDING: skeptic evidence missing \u2014 re-ask with the same images")
        sys.exit(PENDING)

    dump(os.path.join(rd(root, label), "skeptic-verdict.json"),
         {"complete": True, "case": case, "confirmed": confirmed, "retracted": retracted,
          "notes": doc.get("notes", ""), "saved": now()})

    if case == "same":
        if confirmed:
            print("revert: the skeptic confirmed a regression in the newer capture")
            for c in confirmed:
                print(f"  - {c.get('evidence')}: {c.get('what')}")
        else:
            print("clean same: the skeptic named nothing concrete -> revert (tie rule)")
        decision = "reverted"
    elif confirmed:
        print("revert: the skeptic confirmed the named regression")
        for c in confirmed:
            print(f"  - {c.get('evidence')}: {c.get('what')}")
        decision = "reverted"
    else:
        print("keep: the skeptic retracted the only regression; the pick for the new capture stands")
        for r in retracted:
            print(f"  - retracted {r.get('evidence')}: {r.get('why')}")
        decision = "kept"

    compare["skeptic"] = {"case": case, "confirmed": confirmed, "retracted": retracted,
                          "notes": doc.get("notes", "")}
    compare["decision"] = decision
    compare.pop("skeptic_pending", None)
    dump(os.path.join(rd(root, label), "compare-verdict.json"), compare)
    sys.exit(0 if decision == "kept" else 1)


# ---------- orchestration (start / finish / next) ----------

def pick_label(root):
    base = os.path.join(root, "rounds")
    if not os.path.isdir(base):
        return "0"
    if not os.path.exists(os.path.join(base, "0", "verdict.json")):
        return "0"
    n = 1
    while (os.path.exists(os.path.join(base, str(n), "verdict.json")) or
           os.path.exists(os.path.join(base, str(n), "compare-verdict.json"))):
        n += 1
    return str(n)


def last_kept(root, exclude=None):
    base = os.path.join(root, "rounds")
    if not os.path.isdir(base):
        return None
    done = []
    for d in os.listdir(base):
        if not d.isdigit() or d == exclude:
            continue
        c = load(os.path.join(base, d, "compare-verdict.json"), {})
        v = load(os.path.join(base, d, "verdict.json"), {})
        if c.get("decision") == "kept":
            done.append(d)
        elif c.get("decision") == "reverted":
            continue
        elif c.get("complete") and c.get("better_overall") == "new":
            new_letter = "A" if (c.get("mapping") or {}).get("A") == "new" else "B"
            blocking = [r for r in (c.get("regressions") or []) if r.get("worse_in") == new_letter]
            if not blocking:
                done.append(d)
        elif not c and v.get("complete"):
            done.append(d)
    return max(done, key=int) if done else None


def _format_action(cmd):
    return (
        f"\n{_bold('--- ACTION REQUIRED from you (one step) ---')}\n"
        " 1. Open a NEW chat in another model window (a different model, not this agent).\n"
        " 2. Attach the resized images from the folder above, and paste (already on your clipboard!).\n"
        " 3. Copy its reply, then run:\n\n"
        f"    {_bold(cmd)}\n"
    )


def _format_subagent_action(root, label, is_compare, subagent_model):
    prompt_file = os.path.join(rd(root, label), "prompt-compare.md" if is_compare else "prompt.md")
    reply_file = os.path.join(rd(root, label), "subagent-compare-reply.json" if is_compare else "subagent-reply.json")
    upload_dir = os.path.abspath(os.path.join(root, "upload", label))
    finish_cmd = nxt(
        "finish",
        root,
        f"{label} --compare {reply_file}" if is_compare else f"{label} {reply_file}",
    )
    lines = [
        f"\n{_bold('--- SUBAGENT REVIEWER DISPATCH (isolated fresh session) ---')}",
        f"  reviewer_mode  : subagent",
        f"  subagent_model : {subagent_model or 'pro'}",
        f"  prompt_file    : {prompt_file}",
    ]
    if is_compare:
        lines.append(f"  folder_A       : {os.path.join(upload_dir, 'A')}")
        lines.append(f"  folder_B       : {os.path.join(upload_dir, 'B')}")
    else:
        lines.append(f"  images_dir     : {upload_dir}")
    lines.extend([
        f"  save_reply_to  : {reply_file}",
        "  isolation_rule : fresh subagent per pass; pass ONLY prompt_file + image paths (NO code, NO diff, NO round number, NO hints).",
        f"  then           : {_bold(finish_cmd)}\n",
    ])
    return "\n".join(lines)


def cmd_start(args):
    root = args.run_dir
    label_hint = getattr(args, "label", None)
    golden_from = getattr(args, "golden_from", None)
    use_golden = bool(getattr(args, "golden", False) or golden_from)
    if label_hint != "final" and not use_golden and not shutil.which("adb"):
        die("adb is not on PATH, so there is nothing to capture from. Install platform-tools, "
            "or stage images from golden/widget tests and pass --golden (or --golden-from <dir>); "
            "references/capture.md has the exact staging path.")
    if not os.path.exists(os.path.join(root, "config.json")):
        if not (args.screen and args.criteria):
            die('first run needs --screen "..." and --criteria "a,b,c". After that they are remembered.')
        cmd_plan(argparse.Namespace(
            run_dir=root, screen=args.screen, criteria=args.criteria,
            rounds=args.rounds, themes=args.themes, locales=getattr(args, "locales", None),
            reviewer_mode=getattr(args, "reviewer_mode", None),
            subagent_model=getattr(args, "subagent_model", None),
            motion=getattr(args, "motion", None),
            storage_state=getattr(args, "storage_state", None),
            return_mode=getattr(args, "return_mode", None),
            reload_method=getattr(args, "reload_method", None),
            vm_service_uri=getattr(args, "vm_service_uri", None),
            route=getattr(args, "route", None),
            base_tab=getattr(args, "base_tab", None),
        ))
        print()
    cfg = load(os.path.join(root, "config.json"), {})
    eff_reviewer_mode = getattr(args, "reviewer_mode", None) or cfg.get("reviewer_mode") or "manual"
    api_provider = getattr(args, "api", None)
    if eff_reviewer_mode == "api":
        api_provider = _resolve_api_provider(api_provider)
    eff_subagent_model = getattr(args, "subagent_model", None) or cfg.get("subagent_model") or "pro"
    label = str(label_hint or pick_label(root))
    is_final = label == "final"
    is_baseline = label in ("0", "review")

    if not is_final:
        cmd_lint(argparse.Namespace(run_dir=root, path=getattr(args, "lint_path", None) or "lib",
                                    strict=bool(getattr(args, "strict", False))))
        print()

    if is_final:
        print("--final: reusing the last kept captures; no new capture")
    elif golden_from:
        staged = _stage_golden_images(golden_from, os.path.join(root, "shots", label))
        themes_seen = ", ".join(sorted({theme for theme, _ in staged}))
        print(f"--golden-from: staged {len(staged)} image(s) from {golden_from} into "
              f"{os.path.join(root, 'shots', label)}/ ({themes_seen})")
    elif getattr(args, "golden", False):
        print(f"--golden: using the images already in {os.path.join(root, 'shots', label)}/")
    else:
        cmd_shots(argparse.Namespace(
            run_dir=root, label=label, both=args.both, emu=args.emu, device=args.device,
            scroll=args.scroll, resume=args.resume, stitch=args.stitch, themes=args.themes,
            locales=getattr(args, "locales", None),
            keep_duplicate_dark=bool(getattr(args, "keep_duplicate_dark", False)),
            src=getattr(args, "src", None),
            no_hold_check=bool(getattr(args, "no_hold_check", False)),
            allow_transient=bool(getattr(args, "allow_transient", False)),
            no_auto_hold=bool(getattr(args, "no_auto_hold", False)),
        ))
    print()

    no_clip = args.no_clip or bool(api_provider) or (eff_reviewer_mode in ("subagent", "api"))
    all_states = bool(getattr(args, "all_states", False))
    strict_delta = bool(getattr(args, "strict_delta", False))

    if not is_final and not is_baseline:
        # Rounds >= 1: one blind comparison against the last kept round. No score pass.
        kept = args.kept or last_kept(root, exclude=label)
        if not kept or kept == label:
            die(f"round {label} needs a kept round to compare against; run the baseline first")
        if phantom_guard(root, label, kept):
            sys.exit(PENDING)
        cmd_brief(argparse.Namespace(
            run_dir=root, label=label, compare=kept, no_clip=no_clip,
            all_states=all_states, strict_delta=strict_delta,
        ))
        if api_provider:
            _run_api_compare(root, label, kept, api_provider, args.api_model, args.api_url, fast=True)
            return
        if eff_reviewer_mode == "subagent":
            print(_format_subagent_action(root, label, True, eff_subagent_model))
            return
        print(_format_action(f"{nxt('finish', root, f'{label} --compare --clip')}"))
        return

    # Baseline (round 0) or final: a single score pass. The final pass reuses the last kept captures.
    shots_label = None
    if is_final:
        shots_label = args.kept or last_kept(root, exclude=label)
        if not shots_label:
            die("--final needs a kept round; run at least one judged round first")
    cmd_brief(argparse.Namespace(
        run_dir=root, label=label, compare=None, no_clip=no_clip,
        shots_label=shots_label, all_states=all_states, strict_delta=strict_delta,
    ))
    if api_provider:
        prompt_path = os.path.join(rd(root, label), "prompt.md")
        prompt_text = open(prompt_path, encoding="utf-8").read()
        imgs = [(rel, full) for rel, full in _collect_images(os.path.join(root, "upload", label))]
        print(f"\ncalling {api_provider} vision API ({len(imgs)} image(s))...")
        reply_text = _call_vision_api(api_provider, prompt_text, imgs, args.api_model, args.api_url)
        reply_file = os.path.join(rd(root, label), "api-reply.txt")
        open(reply_file, "w", encoding="utf-8").write(reply_text)
        cmd_finish(argparse.Namespace(
            run_dir=root, label=label, reply=reply_file, compare=None, clip=False,
            kept=args.kept, fast=False, api=api_provider, api_model=args.api_model, api_url=args.api_url,
            no_clip=True, all_states=all_states, strict_delta=strict_delta,
        ))
        return

    if eff_reviewer_mode == "subagent":
        print(_format_subagent_action(root, label, False, eff_subagent_model))
        return
    print(_format_action(f"{nxt('finish', root, f'{label} --clip')}"))


def _run_api_compare(root, label, kept, provider, model, api_url, fast=False):
    prompt_path = os.path.join(rd(root, label), "prompt-compare.md")
    prompt_text = open(prompt_path, encoding="utf-8").read()
    imgs = []
    for folder in ("A", "B"):
        for rel, full in _collect_images(os.path.join(root, "upload", label, folder)):
            imgs.append((f"folder {folder} / {rel}", full))
    print(f"\ncalling {provider} vision API for blind A/B ({len(imgs)} image(s))...")
    reply_text = _call_vision_api(provider, prompt_text, imgs, model, api_url)
    reply_file = os.path.join(rd(root, label), "api-compare-reply.txt")
    open(reply_file, "w", encoding="utf-8").write(reply_text)
    cmd_save(argparse.Namespace(run_dir=root, label=label, reply=reply_file, compare=kept, clip=False))
    print()
    cmd_diff(argparse.Namespace(run_dir=root, kept=kept, new=label, fast=fast))


def cmd_finish(args):
    root, label = args.run_dir, args.label
    use_clip = bool(getattr(args, "clip", False))
    fast = bool(getattr(args, "fast", False))
    is_compare = args.compare is not None

    if getattr(args, "skeptic", None):
        cmd_skeptic(root, label, args.skeptic)
        return

    if is_compare:
        kept = args.kept or last_kept(root, exclude=label)
        if not kept or kept == label:
            die(f"no kept round to compare round {label} against; pass --kept <round>")
        comp_reply = None if args.compare == "__CLIP__" else args.compare
        if not comp_reply and not use_clip:
            die("give the compare reply file or pass --clip: hc finish <round> --compare --clip")
        cmd_save(argparse.Namespace(run_dir=root, label=label, reply=comp_reply, compare=kept, clip=use_clip and not comp_reply))
        print()
        cmd_diff(argparse.Namespace(run_dir=root, kept=kept, new=label, fast=fast))
        return

    if args.reply or use_clip:
        cmd_save(argparse.Namespace(run_dir=root, label=label, reply=args.reply, compare=None, clip=use_clip and not args.reply))
        print()
    else:
        die("give the reply file or pass --clip: hc finish <round> --clip")

    if label == "final":
        print(f"final score stored: {os.path.join(rd(root, label), 'verdict.json')}")
        print(f"next: {nxt('status', root)}     # then write the final report or run `hc html --open`")
        return
    if label in ("0", "review"):
        print(f"next: {nxt('start', root)}     # change the design, then capture round 1")
        return
    # Rounds >= 1 are decided with --compare; a plain score reply is not part of the loop.
    print(f"next: {nxt('start', root)}")


def cmd_next(args):
    root = args.run_dir
    if not os.path.exists(os.path.join(root, "config.json")):
        print(nxt('start', root, '--screen "<screen name>" --criteria "clarity,layout,spacing"'))
        return
    rounds = os.path.join(root, "rounds")
    labels = os.listdir(rounds) if os.path.isdir(rounds) else []
    pending = []
    for d in sorted(labels):
        v = load(os.path.join(rounds, d, "verdict.json"), {})
        c = load(os.path.join(rounds, d, "compare-verdict.json"), {})
        if v.get("complete") is False or c.get("complete") is False:
            pending.append(d)
    if pending:
        d = pending[0]
        if load(os.path.join(rounds, d, "compare-verdict.json")):
            print(nxt("finish", root, f"{d} --compare --clip") + "   # the last compare reply was missing or refused")
        else:
            print(nxt("finish", root, f"{d} --clip") + "   # the last reply was missing or refused")
        return
    for d in sorted(labels):
        if load(os.path.join(rounds, d, "compare-verdict.json"), {}).get("skeptic_pending"):
            print(nxt("finish", root, f"{d} --skeptic reply-{d}s.txt") + "   # contested round: skeptic follow-up")
            return
    if "0" not in labels or not load(os.path.join(rounds, "0", "verdict.json"), {}).get("complete"):
        print(nxt("start", root))
        return
    label = pick_label(root)
    if not os.path.isdir(os.path.join(root, "shots", label)):
        print(nxt("start", root))
        return
    kept = last_kept(root, exclude=label)
    if kept and kept != label and not os.path.exists(os.path.join(rounds, label, "compare-verdict.json")):
        print(nxt("finish", root, f"{label} --compare --clip"))
        return
    print(nxt("status", root))


# ---------- 0-token Flutter static preflight check ----------

PREFLIGHT_RULES = [
    ("hardcoded-color", re.compile(r"\bColor\s*\(\s*0x[0-9a-fA-F]{6,8}\s*\)"),
     "Hard-coded hex Color(...); prefer Theme.of(context).colorScheme tokens for dark mode."),
    ("raw-grey-bw", re.compile(r"\bColors\.(grey|black\d*|white\d*)\b"),
     "Raw Colors.grey/black/white; check contrast and dark mode with colorScheme.onSurface."),
    ("raw-fontsize", re.compile(r"\bfontSize\s*:\s*\d"),
     "Raw fontSize; prefer Material 3 textTheme tokens (titleMedium, bodyMedium, labelSmall)."),
    ("wide-fixed-box", re.compile(r"\bwidth\s*:\s*(3[2-9]\d|[4-9]\d\d|\d{4,})\b"),
     "Fixed width >= 320px; risks horizontal overflow on 320dp screens."),
]


# Transient screens: a timer/animation/callback that navigates the app away on its own. The timer and the
# navigation routinely live in different files (a Cubit arms the timer, the widget navigates on the emitted
# state), so detection indexes the whole repo and connects the two by the names they call. All local.

TRANSIENT_TIMER_PATTERNS = [
    ("await Future.delayed", re.compile(r"\bawait\s+Future\.delayed\s*\(")),
    ("Future.delayed", re.compile(r"\bFuture\.delayed\s*\(")),
    ("Timer.periodic", re.compile(r"\bTimer\.periodic\s*\(")),
    ("Timer", re.compile(r"(?<![\w.])Timer\s*\(")),
    ("addPostFrameCallback", re.compile(r"\baddPostFrameCallback\s*\(")),
    (".then", re.compile(r"\.then\s*\(")),
    ("AnimationStatus.completed", re.compile(r"\bAnimationStatus\.completed\b")),
]

TRANSIENT_NAV_PATTERNS = [
    ("pushReplacement", re.compile(r"\bpushReplacement(?:Named)?\b")),
    ("pushAndRemoveUntil", re.compile(r"\bpushAndRemoveUntil\b")),
    ("pushNamedAndRemoveUntil", re.compile(r"\bpushNamedAndRemoveUntil\b")),
    ("goNamed", re.compile(r"\bgoNamed\s*\(")),
    ("context.go", re.compile(r"\bcontext\.go\s*\(")),
    ("shouldNavigate", re.compile(r"\bshouldNavigate\b")),
]

# Kept for anything that imports the old names.
TRANSIENT_TIMER_RE = re.compile(r"\b(Future\.delayed|Timer(?:\.periodic)?)\s*\(")
TRANSIENT_NAV_RE = re.compile(r"\b(pushReplacement|pushAndRemoveUntil|goNamed|shouldNavigate|context\.go)\b")

DART_DEF_RE = re.compile(
    r"^(?:@[\w.]+(?:\([^)]*\))?\s*)*"
    r"(?:static\s+|abstract\s+|external\s+|const\s+|final\s+|late\s+)*"
    r"(?:[\w<>,\[\]\?\. ]+\s+)?"
    r"([A-Za-z_]\w*)\s*(?:<[^<>]*>)?\s*\([^;{}]*\)\s*(?:async\*?|sync\*?)?\s*(?:\{|=>)"
)
DART_CLASS_RE = re.compile(
    r"^\s*(?:abstract\s+|sealed\s+|final\s+|base\s+|interface\s+|augment\s+)*"
    r"(?:class|mixin|enum|typedef|extension)\s+([A-Za-z_]\w*)", re.M
)
DART_KEYWORDS = {
    "if", "for", "while", "switch", "catch", "return", "else", "try", "assert", "do", "new", "const",
    "super", "this", "await", "throw", "case", "in", "is", "as", "on", "with", "extends", "implements",
    "mixin", "class", "enum", "typedef", "get", "set", "operator", "factory", "required", "final", "var",
    "void", "async", "yield", "when", "break", "continue", "rethrow", "defer",
}


def _dart_defs(text):
    """Best-effort `[(name, start_line, end_line)]` for the methods/functions/constructors in one Dart file."""
    lines = text.splitlines()
    defs = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s or s.startswith(("//", "/*", "*", "}")):
            continue
        m = DART_DEF_RE.match(s)
        if not m:
            continue
        name = m.group(1)
        if name in DART_KEYWORDS:
            continue
        defs.append([name, i + 1, len(lines)])
    for idx in range(len(defs) - 1):
        defs[idx][2] = max(defs[idx][1], defs[idx + 1][1] - 1)
    return [tuple(d) for d in defs]


def _dart_symbols(text):
    """Class / mixin / enum / typedef names a Dart file defines (the symbols a Cubit and its widget share)."""
    return set(DART_CLASS_RE.findall(text))


class _TransientIndex:
    """Every Dart file in the scan, with its timer sites, navigation sites, definitions and symbols."""

    def __init__(self, paths):
        self.files = {}
        for p in paths:
            try:
                with open(p, encoding="utf-8", errors="ignore") as fh:
                    self.files[p] = fh.read()
            except OSError:
                continue
        self.defs = {p: _dart_defs(t) for p, t in self.files.items()}
        self.symbols = {p: _dart_symbols(t) for p, t in self.files.items()}
        self.defs_by_name = {}
        for p, ds in self.defs.items():
            for name, start, end in ds:
                self.defs_by_name.setdefault(name, []).append((p, start, end))
        self.timers = []
        self.navs = []
        for p, text in self.files.items():
            real = []
            for i, line in enumerate(text.splitlines(), 1):
                s = line.strip()
                if not s or s.startswith("//"):
                    continue
                for kind, rx in TRANSIENT_TIMER_PATTERNS:
                    if rx.search(line):
                        real.append((p, i, kind))
                        break
                for kind, rx in TRANSIENT_NAV_PATTERNS:
                    if rx.search(line):
                        self.navs.append((p, i, kind))
                        break
            self.timers.extend(real)
            if not real and "splash" in os.path.basename(p).lower():
                # A splash screen that navigates without any timer in sight is still timed (splash plugin, route).
                self.timers.append((p, 1, "splash screen"))
        self.guarded = {p for p, t in self.files.items() if "HILLCLIMB_HOLD" in t}
        self.navs_by_file = {}
        for p, line, kind in self.navs:
            self.navs_by_file.setdefault(p, []).append((line, kind))
        self.timers_by_file = {}
        for p, line, kind in self.timers:
            self.timers_by_file.setdefault(p, []).append((line, kind))

    def enclosing_def(self, path, line):
        """The outermost definition whose body contains `line`, or None."""
        best = None
        for name, start, end in self.defs.get(path, []):
            if start <= line <= end and (best is None or start < best[1]):
                best = (name, start, end)
        return best

    def names_near(self, path, line, stop_after=20):
        """Names defined elsewhere in the repo that this site's code calls or hands around (tear-offs included)."""
        lines = (self.files.get(path) or "").splitlines()
        enc = self.enclosing_def(path, line)
        start = enc[1] if enc else line
        stop = min(len(lines), max(line, start) + stop_after)
        found = set()
        for raw in lines[start - 1:stop]:
            s = raw.strip()
            if not s or s.startswith("//"):
                continue
            for name in re.findall(r"[A-Za-z_]\w*", s):
                if name in self.defs_by_name:
                    found.add(name)
        if enc:
            found.discard(enc[0])
        return found


def _same_feature(a, b):
    """True when two files sit in the same feature folder (same dir, or one dir nests the other)."""
    da = os.path.dirname(os.path.abspath(a)).split(os.sep)
    db = os.path.dirname(os.path.abspath(b)).split(os.sep)
    if da == db:
        return True
    shorter, longer = (da, db) if len(da) <= len(db) else (db, da)
    if len(shorter) < 2:
        return False
    return longer[:len(shorter)] == shorter


def _transient_findings(index):
    """Timer sites connected to navigation sites: same file, one call hop either way, or a shared symbol.

    One finding per navigation site, carrying the timer's file:line, the navigation's file:line and the link
    between them. Files carrying the HILLCLIMB_HOLD guard are treated as already held.
    """
    raw = []

    def add(priority, timer, nav, link):
        raw.append((priority, timer, nav, link))

    for path, timers in index.timers_by_file.items():
        if path in index.guarded:
            continue
        navs = index.navs_by_file.get(path)
        if navs:
            timer = timers[0]
            priority = 3 if timer[1] == "splash screen" else 0
            add(priority, (path, timer[0], timer[1]), (path, navs[0][0], navs[0][1]), "same file")

    # One call hop: the timer's file calls a method whose body navigates somewhere else.
    for path, line, kind in index.timers:
        if path in index.guarded:
            continue
        for name in sorted(index.names_near(path, line)):
            for def_path, def_start, def_end in index.defs_by_name.get(name, []):
                if def_path == path or def_path in index.guarded:
                    continue
                navs = [(l, k) for (l, k) in index.navs_by_file.get(def_path, []) if def_start <= l <= def_end]
                if navs:
                    add(1, (path, line, kind), (def_path, navs[0][0], navs[0][1]),
                        f"{os.path.basename(path)}:{line} calls {name}() defined at "
                        f"{os.path.basename(def_path)}:{def_start}")

    # One call hop, the other direction: the navigating code calls a method that arms a timer elsewhere.
    for nav_path, nav_line, nav_kind in index.navs:
        if nav_path in index.guarded:
            continue
        for name in sorted(index.names_near(nav_path, nav_line)):
            for def_path, def_start, def_end in index.defs_by_name.get(name, []):
                if def_path == nav_path or def_path in index.guarded:
                    continue
                timers = [(l, k) for (l, k) in index.timers_by_file.get(def_path, []) if def_start <= l <= def_end]
                if timers:
                    add(1, (def_path, timers[0][0], timers[0][1]), (nav_path, nav_line, nav_kind),
                        f"{os.path.basename(nav_path)}:{nav_line} navigates; that method calls {name}() defined at "
                        f"{os.path.basename(def_path)}:{def_start}, which arms the timer")

    # Shared symbol (Cubit / state class) inside one feature folder: the timer emits, the widget navigates.
    for path, line, kind in index.timers:
        if path in index.guarded:
            continue
        symbols = set(index.symbols.get(path, set()))
        symbols |= {n for (n, _s, _e) in index.defs.get(path, []) if n[:1].isupper()}
        if not symbols:
            continue
        for nav_path, navs in index.navs_by_file.items():
            if nav_path == path or nav_path in index.guarded or not _same_feature(path, nav_path):
                continue
            nav_text = index.files.get(nav_path) or ""
            shared = sorted(s for s in symbols if re.search(r"\b" + re.escape(s) + r"\b", nav_text))
            if shared:
                add(2, (path, line, kind), (nav_path, navs[0][0], navs[0][1]),
                    f"{os.path.basename(path)}:{line} arms the timer; {os.path.basename(nav_path)}:"
                    f"{navs[0][0]} navigates and shares {shared[0]}")

    findings = []
    seen_nav = set()
    for priority, timer, nav, link in sorted(raw, key=lambda r: r[0]):
        if (nav[0], nav[1]) in seen_nav:
            continue
        seen_nav.add((nav[0], nav[1]))
        findings.append({"timer": timer, "nav": nav, "link": link})
    return findings


def _transient_issue_text(finding):
    tp, tl, tk = finding["timer"]
    np, nl, nk = finding["nav"]
    return "\n".join([
        f"timer:    {tk} at {tp}:{tl}",
        f"navigate: {nk} at {np}:{nl}",
        f"link:     {finding['link']}",
        "Auto-navigating/timed screen detected; guard navigation with "
        "`if (const bool.fromEnvironment('HILLCLIMB_HOLD')) return;` and run with "
        "`--dart-define=HILLCLIMB_HOLD=true` during capture.",
    ])


# ---------- transient screen: runtime confirmation & hold (0 tokens) ----------

TRANSIENT_SECOND_FRAME_DELAY = 1.5


def _identity_texts(xml_text):
    """The labels a screen shows, from a uiautomator dump. None when there is no usable dump."""
    if not xml_text:
        return None
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None
    labels = set()
    for node in root.iter("node"):
        for key in ("text", "content-desc"):
            value = (node.attrib.get(key) or "").strip()
            if value:
                labels.add(value)
    return labels


def _hierarchy_signature(xml_text):
    """A cheap structural fingerprint of one uiautomator dump: node classes and their bounds. None if unusable."""
    if not xml_text:
        return None
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None
    nodes = []
    for node in root.iter("node"):
        nodes.append((node.attrib.get("class", ""), node.attrib.get("bounds", "")))
    return tuple(nodes) or None


def _frame_change_ratio(first, second):
    """Fraction of the content area that differs between two PNG frames, status bar masked. None without Pillow."""
    if not _has_pillow():
        return None
    try:
        from PIL import Image, ImageChops
        a = Image.open(io.BytesIO(first)).convert("L")
        b = Image.open(io.BytesIO(second)).convert("L")
        if a.size != b.size:
            return 1.0
        w, h = a.size
        top, bottom = int(h * 0.10), int(h * 0.88)
        a, b = a.crop((0, top, w, bottom)), b.crop((0, top, w, bottom))
        diff = ImageChops.difference(a, b).point(lambda p: 255 if p > 14 else 0)
        changed = diff.histogram()[255]
        total = diff.size[0] * diff.size[1]
        return (changed / float(total)) if total else 0.0
    except Exception:
        return None


def _runtime_transient_check(target, base_bytes, delay=None, dump_ui=None):
    """Second frame `delay` seconds after the settled baseline: did the screen become a different screen?

    Local only - two screencaps, a masked hash compare, a uiautomator dump. No model calls.
    Returns (verdict, info) with verdict "stable", "same-screen-change" or "different-screen".
    """
    delay = TRANSIENT_SECOND_FRAME_DELAY if delay is None else delay
    dump_ui = dump_ui or _try_adb_dump_ui_xml
    base_fp = _content_fingerprint(base_bytes)
    base_xml, _base_err = dump_ui(target)
    if delay:
        time.sleep(delay)
    later = _adb_screencap(target)
    later_fp = _content_fingerprint(later)
    info = {"base_fingerprint": base_fp, "later_fingerprint": later_fp, "delay_s": delay}
    if later_fp == base_fp:
        info["reason"] = "identical after the delay"
        return "stable", info
    later_xml, _later_err = dump_ui(target)
    base_sig, later_sig = _hierarchy_signature(base_xml), _hierarchy_signature(later_xml)
    if base_sig is not None and base_sig == later_sig:
        info["reason"] = "the same widget tree, only pixels moved"
        return "same-screen-change", info
    base_texts, later_texts = _identity_texts(base_xml), _identity_texts(later_xml)
    ratio = _frame_change_ratio(base_bytes, later)
    info["change_ratio"] = ratio
    if base_texts and later_texts:
        overlap = len(base_texts & later_texts) / float(max(len(base_texts), len(later_texts)))
        info["text_overlap"] = overlap
        if overlap < 0.5:
            info["reason"] = f"only {overlap:.0%} of the on-screen labels survived"
            return "different-screen", info
        info["reason"] = f"{overlap:.0%} of the labels are still on screen"
        return "same-screen-change", info
    if base_texts is not None and not base_texts and later_texts and len(later_texts) >= 2:
        info["reason"] = "an unlabelled frame became a labelled screen"
        return "different-screen", info
    if base_texts is None:
        info["reason"] = "no baseline hierarchy (a running animation blocks uiautomator)"
        return "same-screen-change", info
    if ratio is not None and ratio >= 0.75:
        info["reason"] = f"{ratio:.0%} of the frame changed and no labels survived"
        return "different-screen", info
    info["reason"] = "the frame changed inside the same screen"
    return "same-screen-change", info


def _guard_insert_point(lines, line_no):
    """The line number a `return;` guard can safely go in front of, or None when it is not a plain statement."""
    if not (1 <= line_no <= len(lines)):
        return None
    statement = lines[line_no - 1].strip()
    if not statement.endswith(";") or statement.startswith((")", "}", "=>", ",", "?", ":")):
        return None
    previous = ""
    for i in range(line_no - 2, -1, -1):
        if lines[i].strip():
            previous = lines[i].strip()
            break
    if previous and not previous.endswith((";", "{", "}", ":")) and not previous.startswith("//"):
        return None
    return line_no


def _hold_path(root):
    return os.path.join(root, "transient_hold.json")


def _apply_transient_guard(root, finding, fatal=True):
    """Insert `if (kDebugMode) return;` in front of the timed navigation and record it for the cleanup.

    With `fatal=False` a site that cannot take a guard returns None instead of stopping the run, so the auto-hold
    loop can try the next candidate.
    """
    nav_path, nav_line = finding["nav"][0], finding["nav"][1]
    timer_path, timer_line = finding["timer"][0], finding["timer"][1]
    for path, line in ((nav_path, nav_line), (timer_path, timer_line)):
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                lines = fh.read().splitlines(keepends=True)
        except OSError:
            continue
        if "HILLCLIMB_HOLD" in "".join(lines):
            continue
        at = _guard_insert_point(lines, line)
        if at is None:
            continue
        indent = re.match(r"[ \t]*", lines[at - 1]).group(0)
        guard = f"{indent}if (kDebugMode) return; // hillclimb: temporary hold - remove after climb\n"
        lines.insert(at - 1, guard)
        import_added = False
        text = "".join(lines)
        if not re.search(r"import\s+'package:flutter/(foundation|material|widgets|cupertino)\.dart'", text):
            imports = [i for i, l in enumerate(lines) if l.strip().startswith("import ")]
            lines.insert((imports[-1] + 1) if imports else 0, "import 'package:flutter/foundation.dart';\n")
            import_added = True
            text = "".join(lines)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        record = {
            "id": f"guard:{os.path.abspath(path)}:{at}", "kind": "guard",
            "file": os.path.abspath(path), "line": at, "guard_line": guard, "import_added": import_added,
            "timer": [timer_path, timer_line], "timer_kind": finding["timer"][2],
            "nav": [nav_path, nav_line], "link": finding["link"],
            "when": now(), "reverted": False,
        }
        holds = load(_hold_path(root), [])
        holds = holds if isinstance(holds, list) else []
        holds = [h for h in holds if h.get("reverted") or h.get("file") != record["file"]]
        holds.append(record)
        dump(_hold_path(root), holds)
        return record
    if not fatal:
        return None
    die("transient screen: no safe place for an `if (kDebugMode) return;` guard.\n"
        f"  timer    {timer_path}:{timer_line}\n  navigate {nav_path}:{nav_line}\n  link     {finding['link']}\n"
        "  (if a HILLCLIMB_HOLD guard is already there, run `hc reload` then `hc reload --restart`.)\n"
        "  add the guard by hand around the timed callback, or pass --allow-transient to keep this capture.")


def _drop_shot(path):
    """Remove a capture that would show the destination screen instead of the screen under review."""
    if not path:
        return
    try:
        os.remove(path)
        print(f"dropped {path}", file=sys.stderr)
    except OSError:
        pass


# ---------- transient screen: auto-hold loop (0 tokens) ----------

AUTO_HOLD_MAX_CANDIDATES = 3
AUTO_HOLD_PAUSE_TIMEOUT = 2.0
HOOK_HELPER_REL = os.path.join("lib", "app", "hillclimb_debug_extensions.dart")

HOOK_HEADER = """\
// hillclimb: debug-only VM Service extensions, added by the flutter-hillclimb skill.
// Additive by design: this file is only created when the project has none.
import 'dart:developer' as developer;

import 'package:flutter/foundation.dart';
"""

HOOK_NAVIGATOR_KEY_SOURCE = HOOK_HEADER + """import 'package:flutter/widgets.dart';

/// The navigator the hillclimb hook drives. Attached to MaterialApp in debug builds only.
final GlobalKey<NavigatorState> hillclimbNavigatorKey = GlobalKey<NavigatorState>();

bool _hillclimbRegistered = false;

void registerHillclimbDebugExtensions() {
  if (!kDebugMode || _hillclimbRegistered) return;
  _hillclimbRegistered = true;
  developer.registerExtension('ext.hillclimb.navigate', (_, params) async {
    final route = params['route'] ?? '/';
    final navigator = hillclimbNavigatorKey.currentState;
    if (navigator != null) {
      if (route.isEmpty || route == '/') {
        navigator.popUntil((r) => r.isFirst);
      } else {
        navigator.pushNamed(route);
      }
    }
    return developer.ServiceExtensionResponse.result('{"ok":true}');
  });
}
"""

HOOK_GO_ROUTER_SOURCE = HOOK_HEADER + """import '%s';

bool _hillclimbRegistered = false;

void registerHillclimbDebugExtensions() {
  if (!kDebugMode || _hillclimbRegistered) return;
  _hillclimbRegistered = true;
  developer.registerExtension('ext.hillclimb.navigate', (_, params) async {
    %s.go(params['route'] ?? '/');
    return developer.ServiceExtensionResponse.result('{"ok":true}');
  });
}
"""

HOOK_ROUTER_DELEGATE_SOURCE = HOOK_HEADER + """import 'package:flutter/services.dart';

bool _hillclimbRegistered = false;

void registerHillclimbDebugExtensions() {
  if (!kDebugMode || _hillclimbRegistered) return;
  _hillclimbRegistered = true;
  developer.registerExtension('ext.hillclimb.navigate', (_, params) async {
    // A Router hands this to its delegate through setNewRoutePath.
    SystemNavigator.routeInformationUpdated(uri: Uri.parse(params['route'] ?? '/'), replace: true);
    return developer.ServiceExtensionResponse.result('{"ok":true}');
  });
}
"""


def _hook_helper_source(router):
    """The helper file for the router the app actually uses."""
    kind = (router or {}).get("kind") or "navigator_key"
    if kind == "go_router":
        return HOOK_GO_ROUTER_SOURCE % (router.get("import") or "package:flutter/material.dart",
                                        router.get("instance") or "router")
    if kind == "router_delegate":
        return HOOK_ROUTER_DELEGATE_SOURCE
    return HOOK_NAVIGATOR_KEY_SOURCE


AUTO_HOLD_SHORT_TIMER_S = 2.0
VM_URI_FILE = "vm_service_uri.txt"

DURATION_RE = re.compile(r"Duration\s*\(([^)]*)\)")
DURATION_UNITS = {"days": 86400.0, "hours": 3600.0, "minutes": 60.0, "seconds": 1.0,
                  "milliseconds": 0.001, "microseconds": 1e-6}
GO_ROUTER_RE = re.compile(r"(?:final|late\s+final|var|static\s+final)?\s*([A-Za-z_]\w*)\s*=\s*GoRouter\s*\(")
ROUTER_DELEGATE_RE = re.compile(r"class\s+([A-Za-z_]\w*)\s+extends\s+RouterDelegate\b")


def _duration_seconds(text):
    """The length of the first `Duration(...)` in a snippet, in seconds, or None when it is not a literal."""
    match = DURATION_RE.search(text or "")
    if not match:
        return None
    total = 0.0
    found = False
    for name, value in re.findall(r"(\w+)\s*:\s*(\d+(?:\.\d+)?)", match.group(1)):
        scale = DURATION_UNITS.get(name)
        if scale is None:
            continue
        total += float(value) * scale
        found = True
    return total if found else None


def _timer_seconds(index, finding):
    """How long the timed callback waits before it navigates, read from the source, or None if not literal."""
    path, line = finding["timer"][0], finding["timer"][1]
    lines = (index.files.get(path) or "").splitlines()
    window = " ".join(lines[max(0, line - 1):line + 4])
    return _duration_seconds(window)


def _detect_router(files, project_root):
    """What the app navigates with, so the generated hook can drive it: go_router, a Router delegate, or a key."""
    for path in files:
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                text = fh.read()
        except OSError:
            continue
        router = GO_ROUTER_RE.search(text)
        if router:
            return {"kind": "go_router", "instance": router.group(1),
                    "import": _package_import(project_root, path), "file": path}
        delegate = ROUTER_DELEGATE_RE.search(text)
        if delegate:
            return {"kind": "router_delegate", "instance": delegate.group(1),
                    "import": _package_import(project_root, path), "file": path}
    return {"kind": "navigator_key"}


def _remember_vm_service_uri(root, uri):
    """Keep the last working VM Service URI in the run dir, so a later run does not have to find it again."""
    if not root or not uri:
        return
    try:
        with open(os.path.join(root, VM_URI_FILE), "w", encoding="utf-8") as fh:
            fh.write(uri.strip() + "\n")
    except OSError:
        pass


def _vm_service_uri_from_run(root):
    """The last working VM Service URI this run dir has seen, or ''."""
    path = os.path.join(root or "", VM_URI_FILE)
    if not path or not os.path.exists(path):
        return ""
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def _launch_command(root):
    """The `flutter run` line that writes its VM Service URI where the skill will find it."""
    return f"flutter run --vmservice-out-file={os.path.join(root, VM_URI_FILE)}"


class _AutoHoldSession:
    """Every edit one capture run made, so the run can put the project back exactly as it found it."""

    def __init__(self, root):
        self.root = root
        self.records = []

    def add(self, record):
        if record:
            self.records.append(record)
        return record

    def revert_all(self, verbose=True):
        reverted = []
        for record in self.records:
            if record.get("reverted"):
                continue
            path, removed = _revert_hold_record(record)
            record["reverted"] = True
            record["reverted_at"] = now()
            reverted.append((path, removed))
            if verbose:
                print(f"reverted {path}" + ("" if removed else " (the inserted line was not found)"))
        self.persist()
        return reverted

    def persist(self):
        """Write these records back into the run's transient_hold.json, so `hc hold` still knows about them."""
        if not self.records:
            return
        holds = load(_hold_path(self.root), [])
        holds = holds if isinstance(holds, list) else []
        by_id = {h.get("id"): i for i, h in enumerate(holds)}
        for record in self.records:
            if record.get("id") in by_id:
                holds[by_id[record["id"]]] = record
            else:
                holds.append(record)
        dump(_hold_path(self.root), holds)


def _revert_hold_record(record):
    """Undo one recorded edit: the guard line and its import, a wired hook line, or a created hook file."""
    path = record.get("file") or ""
    kind = record.get("kind") or "guard"
    if kind == "hook-file":
        if os.path.exists(path):
            try:
                os.remove(path)
                return path, True
            except OSError:
                return path, False
        return path, False
    if not path or not os.path.exists(path):
        return path, False
    with open(path, encoding="utf-8", errors="ignore") as fh:
        lines = fh.read().splitlines(keepends=True)
    if kind == "hook-line":
        target = record.get("line_text") or ""
        kept = [l for l in lines if l.rstrip("\n") != target.rstrip("\n")]
    else:
        guard = record.get("guard_line") or ""
        kept = [l for l in lines if l.rstrip("\n") != guard.rstrip("\n")]
        if record.get("import_added"):
            kept = [l for l in kept if l.strip() != "import 'package:flutter/foundation.dart';"]
    removed = len(kept) != len(lines)
    if removed:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("".join(kept))
    return path, removed


def _revert_record(root, record):
    """Undo one edit right away (a candidate that did not hold) and mark it reverted in transient_hold.json."""
    if not record or record.get("reverted"):
        return None
    path, removed = _revert_hold_record(record)
    record["reverted"] = True
    record["reverted_at"] = now()
    print(f"auto-hold: reverted {path}" + ("" if removed else " (the guard line was not found)"))
    holds = load(_hold_path(root), [])
    holds = holds if isinstance(holds, list) else []
    for index, existing in enumerate(holds):
        if existing.get("id") == record.get("id"):
            holds[index] = record
    dump(_hold_path(root), holds)
    return path, removed


def _record_edit(root, path, line_text, kind, session, note):
    """Remember one additive edit so the run can undo it, and keep transient_hold.json current."""
    record = {
        "id": f"{kind}:{os.path.abspath(path)}:{line_text.strip()}", "kind": kind,
        "file": os.path.abspath(path), "line_text": line_text, "note": note,
        "when": now(), "reverted": False,
    }
    holds = load(_hold_path(root), [])
    holds = holds if isinstance(holds, list) else []
    holds.append(record)
    dump(_hold_path(root), holds)
    if session is not None:
        session.add(record)
    return record


def _enclosing_class(text, line):
    """The class / mixin / enum a line sits inside (Dart does not nest these in practice)."""
    best = None
    for number, raw in enumerate(text.splitlines(), 1):
        if number > line:
            break
        match = DART_CLASS_RE.match(raw)
        if match:
            best = match.group(1)
    return best


def _candidate_tier(index, finding):
    """How close a timed callback sits to the navigation it causes: 0 same file, 1 same class, 2 a hop away."""
    timer_path, timer_line = finding["timer"][0], finding["timer"][1]
    nav_path, nav_line = finding["nav"][0], finding["nav"][1]
    if os.path.abspath(timer_path) == os.path.abspath(nav_path):
        return 0
    timer_class = _enclosing_class(index.files.get(timer_path) or "", timer_line)
    nav_class = _enclosing_class(index.files.get(nav_path) or "", nav_line)
    if timer_class and timer_class == nav_class:
        return 1
    return 2


def _rank_transient_candidates(index, findings, limit=AUTO_HOLD_MAX_CANDIDATES):
    """The callbacks worth trying, nearest link first, at most `limit` of them."""
    ranked = []
    for order, finding in enumerate(findings):
        item = dict(finding)
        item["tier"] = _candidate_tier(index, finding)
        ranked.append((item["tier"], order, item))
    ranked.sort(key=lambda row: (row[0], row[1]))
    return [item for _tier, _order, item in ranked[:limit]]


def _project_root(src):
    """The Dart package root that holds `lib/`, worked out from the path the user passed to --src."""
    path = os.path.abspath(src)
    if not os.path.isdir(path):
        path = os.path.dirname(path)
    for _ in range(8):
        if os.path.exists(os.path.join(path, "pubspec.yaml")):
            return path
        parent = os.path.dirname(path)
        if parent == path:
            break
        path = parent
    parts = os.path.abspath(src).split(os.sep)
    if "lib" in parts:
        return os.sep.join(parts[:parts.index("lib")]) or os.sep
    return os.path.dirname(os.path.abspath(src))


def _package_import(project_root, target_path):
    """A `package:` import for a file inside lib/, falling back to a relative path when pubspec has no name."""
    rel = os.path.relpath(target_path, os.path.join(project_root, "lib")).replace(os.sep, "/")
    name = ""
    pubspec = os.path.join(project_root, "pubspec.yaml")
    if os.path.exists(pubspec):
        try:
            with open(pubspec, encoding="utf-8", errors="ignore") as fh:
                match = re.search(r"^name:\s*([A-Za-z_]\w*)", fh.read(), re.M)
            if match:
                name = match.group(1)
        except OSError:
            name = ""
    return f"package:{name}/{rel}" if name else rel


def _ensure_import(root, path, import_line, session=None):
    """Add one import line after the last existing import, and record it."""
    with open(path, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    if import_line.strip() in text:
        return False
    lines = text.splitlines(keepends=True)
    imports = [i for i, line in enumerate(lines) if line.strip().startswith("import ")]
    lines.insert((imports[-1] + 1) if imports else 0, import_line)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("".join(lines))
    _record_edit(root, path, import_line, "hook-line", session, "imported the navigate hook")
    return True


# ---------- widget-tree hash and frame-settle probes (debug extensions) ----------

PROBE_HELPER_REL = os.path.join("lib", "app", "hillclimb_debug_probe.dart")
# How long the frames have to stay quiet before the screen counts as settled, and the ceiling for the wait.
PROBE_QUIET_MS = 500
PROBE_TIMEOUT_MS = 20000
PROBE_TIMEOUT_S = (PROBE_TIMEOUT_MS / 1000) + 5

PROBE_HELPER_SOURCE = """\
// hillclimb: debug-only VM Service probes, added by the flutter-hillclimb skill.
// Registers ext.hillclimb.framesSettled in debug builds only.
// Additive by design: nothing here runs in a release build.
import 'dart:convert';
import 'dart:developer' as developer;

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

bool _hillclimbProbeRegistered = false;

void registerHillclimbDebugProbe() {
  if (!kDebugMode || _hillclimbProbeRegistered) return;
  _hillclimbProbeRegistered = true;

  developer.registerExtension('ext.hillclimb.framesSettled', (_, params) async {
    final quietMs = int.tryParse(params['quiet_ms'] ?? '') ?? 500;
    final timeoutMs = int.tryParse(params['timeout_ms'] ?? '') ?? 20000;
    final payload = await _hillclimbWaitForFrames(quietMs, timeoutMs);
    return developer.ServiceExtensionResponse.result(jsonEncode(payload));
  });
}

Future<Map<String, Object?>> _hillclimbWaitForFrames(int quietMs, int timeoutMs) async {
  final binding = WidgetsBinding.instance;
  final started = DateTime.now();
  var lastStamp = binding.currentFrameTimeStamp;
  var lastActivity = DateTime.now();
  var frames = 0;
  while (DateTime.now().difference(started).inMilliseconds < timeoutMs) {
    if (!binding.hasScheduledFrame) binding.scheduleFrame();
    await binding.endOfFrame;
    frames += 1;
    final stamp = binding.currentFrameTimeStamp;
    final busy = binding.hasScheduledFrame || binding.transientCallbackCount > 0 || stamp != lastStamp;
    if (busy) lastActivity = DateTime.now();
    lastStamp = stamp;
    final quietFor = DateTime.now().difference(lastActivity).inMilliseconds;
    if (quietFor >= quietMs) {
      return <String, Object?>{
        'settled': true,
        'waited_ms': DateTime.now().difference(started).inMilliseconds,
        'frames': frames,
      };
    }
  }
  return <String, Object?>{
    'settled': false,
    'waited_ms': DateTime.now().difference(started).inMilliseconds,
    'frames': frames,
    'reason': 'still busy after the timeout',
  };
}
"""


def _wire_probe_hook(root, src, session=None):
    """Add the probe extensions as their own kDebugMode file, wired additively next to runApp(.

    Kept separate from the navigate hook so a project that already has that file keeps it untouched.
    """
    files = _dart_files(src) if os.path.isdir(src) else ([src] if str(src).endswith(".dart") else [])
    if not files:
        return False, f"no Dart files under {src}"
    for path in files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if "ext.hillclimb.framesSettled" in text and "registerExtension" in text:
            helper = os.path.join(_project_root(src), PROBE_HELPER_REL)
            if os.path.isfile(helper):
                with open(helper, encoding="utf-8", errors="ignore") as fh:
                    if "ext.hillclimb.treeHash" in fh.read():
                        with open(helper, "w", encoding="utf-8") as out:
                            out.write(PROBE_HELPER_SOURCE)
                        return True, (f"updated {os.path.basename(helper)}: dropped the tree-hash extension, "
                                      "keeping the frame-settle one. Reload once (`hc reload --restart`).")
            return True, f"ext.hillclimb.framesSettled is already registered in {os.path.basename(path)}"
    project_root = _project_root(src)
    main_file = None
    for path in files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            if main_file is None and "runApp(" in fh.read():
                main_file = path
    if not main_file:
        return False, "no Dart file calls runApp(, so the probe has nowhere to register from"
    helper = os.path.join(project_root, PROBE_HELPER_REL)
    created = False
    if not os.path.exists(helper):
        os.makedirs(os.path.dirname(helper), exist_ok=True)
        with open(helper, "w", encoding="utf-8") as fh:
            fh.write(PROBE_HELPER_SOURCE)
        created = True
        _record_edit(root, helper, PROBE_HELPER_SOURCE, "probe-file", session,
                     "created the debug-only probe extensions")
    import_line = f"import '{_package_import(project_root, helper)}';\n"
    _ensure_import(root, main_file, import_line, session)
    with open(main_file, encoding="utf-8", errors="ignore") as fh:
        lines = fh.read().splitlines(keepends=True)
    if not any("registerHillclimbDebugProbe(" in line for line in lines):
        at = next(i for i, line in enumerate(lines) if "runApp(" in line)
        indent = re.match(r"[ \t]*", lines[at]).group(0)
        call = f"{indent}registerHillclimbDebugProbe();\n"
        lines.insert(at, call)
        with open(main_file, "w", encoding="utf-8") as fh:
            fh.write("".join(lines))
        _record_edit(root, main_file, call, "probe-line", session, "registered the probe extensions")
    made = f"created {os.path.relpath(helper, project_root)}" if created else "probe file already present"
    return True, f"wired ext.hillclimb.framesSettled ({made}; edited {os.path.basename(main_file)})"


def _vm_service_call_extension_json(http_base, ext_name, params=None, timeout=30.0):
    """Invoke a Dart VM Service extension and return (ok, payload) with the payload decoded from its data."""
    if not http_base:
        return False, {}
    try:
        req = urllib.request.Request(f"{http_base}getVM", method="GET")
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            vm_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        isolates = (vm_data.get("result") or {}).get("isolates") or []
        isolate_id = isolates[0].get("id") if isolates else None
        if not isolate_id:
            return False, {}
        q = {"isolateId": isolate_id}
        for k, v in (params or {}).items():
            q[str(k)] = str(v)
        ext_req = urllib.request.Request(f"{http_base}{ext_name}?{urllib.parse.urlencode(q)}", method="GET")
        with urllib.request.urlopen(ext_req, timeout=timeout) as resp:
            ext_data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if "error" in ext_data or "result" not in ext_data:
            return False, {}
        data = (ext_data.get("result") or {}).get("data")
        if isinstance(data, str):
            try:
                return True, json.loads(data)
            except ValueError:
                return True, {"raw": data}
        return True, (data if isinstance(data, dict) else {})
    except Exception:
        return False, {}


def _probe_base_url(root, cfg=None):
    """The VM Service HTTP base this run last used, or discovery through adb."""
    cfg = cfg or {}
    base = _normalize_vm_service_http(cfg.get("vm_service_uri") or _vm_service_uri_from_run(root))
    if base:
        return base, None
    base, port = _discover_vm_service()
    if base:
        _remember_vm_service_uri(root, base)
    return base, port


def cmd_probe(args):
    """Settle the frame loop for a round, without taking a screenshot."""
    root = args.run_dir
    label = str(args.label or "0")
    cfg = config_for(root) if os.path.exists(os.path.join(root, "config.json")) else {}
    src = getattr(args, "src", None) or cfg.get("src")
    if getattr(args, "install", False):
        if not src:
            die("--install needs --src <dart source folder> so the probe file knows where the app lives")
        ok, detail = _wire_probe_hook(root, src)
        if not ok:
            die(f"could not wire the probe extensions: {detail}")
        print(f"probe: {detail}")
        print("probe: reload the app once (`hc reload --restart`) so the extensions register, "
              "then run `hc probe <run> --label <round>` again.")
        return
    base, port = _probe_base_url(root, cfg)
    if not base:
        die("no VM Service connection: launch the app with "
            f"`{_launch_command(root)}`, or pass --vm-service-uri once through `hc plan`.")
    try:
        ok, settle = _vm_service_call_extension_json(
            base, "ext.hillclimb.framesSettled",
            {"quiet_ms": int(args.quiet_ms), "timeout_ms": int(args.timeout_ms)},
            timeout=(int(args.timeout_ms) / 1000) + 5)
        if not ok:
            die("the app does not register ext.hillclimb.framesSettled. Add the probe file with "
                "`hc probe --install --src <dart source folder>`, then `hc reload --restart`. "
                "Nothing was captured or recorded.")
        waited = int(settle.get("waited_ms") or 0)
        if settle.get("settled"):
            print(f"frames : settled in {waited / 1000:.1f}s ({settle.get('frames', 0)} frame(s))")
        else:
            print(f"frames : still busy after {waited / 1000:.1f}s", file=sys.stderr)
        if not settle.get("settled"):
            sys.exit(1)
    finally:
        _cleanup_vm_forward(port)


def _probe_before_capture(root, label, cfg=None):
    """Settle the frame loop when the app registers the probe.

    Silent and harmless when it cannot: an app without the extensions, or no VM Service, captures as before.
    """
    base, port = _probe_base_url(root, cfg)
    if not base:
        return None
    try:
        ok, settle = _vm_service_call_extension_json(
            base, "ext.hillclimb.framesSettled",
            {"quiet_ms": PROBE_QUIET_MS, "timeout_ms": PROBE_TIMEOUT_MS}, timeout=PROBE_TIMEOUT_S)
        if not ok:
            return None
        waited = int(settle.get("waited_ms") or 0)
        if settle.get("settled"):
            print(f"frames : settled in {waited / 1000:.1f}s ({settle.get('frames', 0)} frame(s))")
        else:
            print(f"frames : still busy after {waited / 1000:.1f}s - capturing anyway", file=sys.stderr)
        return settle
    finally:
        _cleanup_vm_forward(port)


def _wire_navigate_hook(root, src, session=None):
    """Add `ext.hillclimb.navigate` the way the skill documents: a standalone kDebugMode file, wired additively.

    Never rewrites or removes existing debug code. The helper file is only created when the project has none,
    the import and the registration call go next to `runApp(`, and a navigator key is attached to MaterialApp
    only when the app does not set one already. Every edit is recorded so the run can undo it.
    """
    if os.path.isdir(src):
        files = _dart_files(src)
    else:
        files = [src] if str(src).endswith(".dart") else []
    if not files:
        return False, f"no Dart files under {src}"
    for path in files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if "ext.hillclimb.navigate" in text and "registerExtension" in text:
            return True, f"ext.hillclimb.navigate is already registered in {os.path.basename(path)}"

    project_root = _project_root(src)
    helper = os.path.join(project_root, HOOK_HELPER_REL)
    main_file = None
    widget_file = None
    for path in files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if main_file is None and "runApp(" in text:
            main_file = path
        if widget_file is None and ("MaterialApp" in text or "CupertinoApp" in text or "WidgetsApp" in text):
            widget_file = path
    if not main_file:
        return False, "no Dart file calls runApp(, so the hook has nowhere to register from"
    if not widget_file:
        return False, "no Dart file builds MaterialApp / CupertinoApp, so the hook has nowhere to attach"
    router = _detect_router(files, project_root)
    with open(widget_file, encoding="utf-8", errors="ignore") as fh:
        widget_text = fh.read()
    if router["kind"] == "navigator_key":
        existing_key = re.search(r"navigatorKey:\s*([A-Za-z_]\w*)", widget_text)
        if existing_key and existing_key.group(1) != "hillclimbNavigatorKey":
            return False, (f"{os.path.basename(widget_file)} already sets navigatorKey: {existing_key.group(1)}, and "
                           "the hook will not rewrite existing code: register --route with your own callback, or add "
                           "the hc nav steps")
    source = _hook_helper_source(router)
    created = False
    if not os.path.exists(helper):
        os.makedirs(os.path.dirname(helper), exist_ok=True)
        with open(helper, "w", encoding="utf-8") as fh:
            fh.write(source)
        created = True
        _record_edit(root, helper, source, "hook-file", session, "created the debug-only navigate hook")

    import_line = f"import '{_package_import(project_root, helper)}';\n"
    edited = []

    _ensure_import(root, main_file, import_line, session)
    with open(main_file, encoding="utf-8", errors="ignore") as fh:
        lines = fh.read().splitlines(keepends=True)
    if not any("registerHillclimbDebugExtensions(" in line for line in lines):
        at = next(i for i, line in enumerate(lines) if "runApp(" in line)
        indent = re.match(r"[ \t]*", lines[at]).group(0)
        call = f"{indent}registerHillclimbDebugExtensions();\n"
        lines.insert(at, call)
        with open(main_file, "w", encoding="utf-8") as fh:
            fh.write("".join(lines))
        _record_edit(root, main_file, call, "hook-line", session, "registered the navigate hook")
    edited.append(main_file)

    if router["kind"] == "navigator_key" and "navigatorKey:" not in widget_text:
        _ensure_import(root, widget_file, import_line, session)
        with open(widget_file, encoding="utf-8", errors="ignore") as fh:
            lines = fh.read().splitlines(keepends=True)
        at = next(i for i, line in enumerate(lines) if "MaterialApp(" in line)
        indent = re.match(r"[ \t]*", lines[at]).group(0)
        key_line = f"{indent}  navigatorKey: hillclimbNavigatorKey,\n"
        lines.insert(at + 1, key_line)
        with open(widget_file, "w", encoding="utf-8") as fh:
            fh.write("".join(lines))
        _record_edit(root, widget_file, key_line, "hook-line", session,
                     "attached hillclimbNavigatorKey to MaterialApp")
        edited.append(widget_file)
    where = ", ".join(sorted({os.path.relpath(p, project_root) for p in edited}))
    made = f"created {os.path.relpath(helper, project_root)}" if created else "hook file already present"
    drives = {
        "go_router": f"drives {router.get('instance')}.go(route)",
        "router_delegate": "drives the Router through routeInformationUpdated (setNewRoutePath)",
        "navigator_key": "drives hillclimbNavigatorKey",
    }[router["kind"]]
    return True, f"wired ext.hillclimb.navigate ({made}; {drives}; edited {where})"


def _auto_hold_reload(root, target, cfg, vm_base=None):
    """`hc reload` then `hc reload --restart`, in that order: a restart alone reuses the previously built kernel."""
    cfg = cfg or {}
    remembered = _vm_service_uri_from_run(root)
    uri = cfg.get("vm_service_uri") or remembered or ""
    source = "the run's saved URI" if (not cfg.get("vm_service_uri") and remembered) else "--vm-service-uri"
    base = _normalize_vm_service_http(uri) if uri else _normalize_vm_service_http(vm_base or "")
    if not base:
        return False, ("no VM Service connection: launch the app with "
                       f"`{_launch_command(root)}`, or pass --vm-service-uri (the Debug Console URL) once")
    if not uri:
        source = "logcat"
    _remember_vm_service_uri(root, base)
    print(f"auto-hold: VM Service from {source} ({base})")
    for restart in (False, True):
        ok, detail = _dds_reload_sources(base, restart=restart)
        if not ok:
            label = "hc reload --restart" if restart else "hc reload"
            return False, f"`{label}` failed ({detail})"
        action = "Hot Restart" if restart else "Hot Reload"
        print(f"auto-hold: {action} + host recompile via DDS `{detail}` (0 tokens)")
        time.sleep(1.5 if restart else 0.7)
    return True, "reload + restart"


def _auto_hold_return(root, target, cfg, vm_base):
    """Back to the screen under review: the navigate hook first, then the registered nav steps."""
    cfg = cfg or {}
    route = cfg.get("route") or ""
    tab = cfg.get("base_tab")
    base = vm_base or _normalize_vm_service_http(cfg.get("vm_service_uri") or "")
    if base and _vm_service_navigate(base, route=route, tab=tab):
        return True, "ext.hillclimb.navigate"
    steps = cfg.get("nav_steps") or []
    if steps and _replay_nav_steps(target, steps):
        return True, f"{len(steps)} nav_steps"
    return False, "no navigate hook and no nav_steps"


def _auto_hold_cycle(root, target, cfg, vm_base, session=None, src=None):
    """Reload, restart, and come back to the screen; wire the navigate hook once when the app has neither route."""
    ok, detail = _auto_hold_reload(root, target, cfg, vm_base=vm_base)
    if not ok:
        return False, detail
    ok, how = _auto_hold_return(root, target, cfg, vm_base)
    if ok:
        print(f"auto-hold: back on the screen via {how} (0 tokens)")
        return True, how
    if not src:
        return False, f"{how}, and no --src to wire a hook from"
    wired, wire_detail = _wire_navigate_hook(root, src, session=session)
    if not wired:
        return False, f"{how}; wiring ext.hillclimb.navigate failed: {wire_detail}"
    print(f"auto-hold: {wire_detail}")
    ok, detail = _auto_hold_reload(root, target, cfg, vm_base=vm_base)
    if not ok:
        return False, detail
    ok, how = _auto_hold_return(root, target, cfg, vm_base)
    if not ok:
        return False, f"the hook was wired but the app still did not come back ({how})"
    print(f"auto-hold: back on the screen via {how} (0 tokens)")
    return True, how


def _vm_service_rpc(http_base, method, params=None, timeout=3.0):
    """One VM Service RPC over the HTTP interface the skill already uses. Returns (ok, result_or_error)."""
    if not http_base or not method:
        return False, "no VM Service connection"
    query = urllib.parse.urlencode({str(k): str(v) for k, v in (params or {}).items()})
    url = f"{http_base}{method}" + (f"?{query}" if query else "")
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
    except Exception as exc:
        return False, str(exc)
    if "error" in data:
        err = data.get("error") or {}
        return False, err.get("message") or str(err)
    return True, data.get("result")


def _vm_service_rpc_ws(http_base, method, params=None, timeout=6.0):
    """The same RPC over the websocket JSON-RPC channel, for anything the HTTP interface refuses."""
    if not http_base or not method:
        return False, "no VM Service connection"
    parsed = urllib.parse.urlparse(http_base)
    host = parsed.hostname
    if not host:
        return False, "invalid VM Service URI"
    is_tls = parsed.scheme == "https"
    port = parsed.port or (443 if is_tls else 80)
    ws_path = parsed.path.rstrip("/") + "/ws"
    raw_sock = None
    sock = None
    try:
        raw_sock = socket.create_connection((host, port), timeout=min(timeout, 5.0))
        sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=host) if is_tls else raw_sock
        sock.settimeout(min(timeout, 5.0))
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {ws_path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(handshake.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                return False, "websocket closed during handshake"
            buf += chunk
        header, buf = buf.split(b"\r\n\r\n", 1)
        if b"101" not in header.split(b"\r\n", 1)[0]:
            return False, "websocket upgrade rejected"

        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}).encode("utf-8")
        mask = os.urandom(4)
        frame = bytearray([0x81])
        length = len(body)
        if length < 126:
            frame.append(0x80 | length)
        elif length < 65536:
            frame.append(0x80 | 126)
            frame.extend(struct.pack("!H", length))
        else:
            frame.append(0x80 | 127)
            frame.extend(struct.pack("!Q", length))
        frame.extend(mask)
        frame.extend(bytes(b ^ mask[i % 4] for i, b in enumerate(body)))
        sock.sendall(frame)

        def read_exact(count):
            nonlocal buf
            while len(buf) < count:
                chunk = sock.recv(4096)
                if not chunk:
                    raise EOFError("websocket closed")
                buf += chunk
            out, buf = buf[:count], buf[count:]
            return out

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            b1, b2 = read_exact(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", read_exact(8))[0]
            masked = (b2 & 0x80) != 0
            mask = read_exact(4) if masked else None
            payload = read_exact(length)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:
                return False, "websocket closed before the reply"
            if opcode != 0x1:
                continue
            try:
                msg = json.loads(payload.decode("utf-8", errors="ignore"))
            except ValueError:
                continue
            if msg.get("id") != 1:
                continue
            if "error" in msg:
                err = msg.get("error") or {}
                return False, err.get("message") or str(err)
            return True, msg.get("result")
        return False, "no reply over the websocket before the timeout"
    except Exception as exc:
        return False, str(exc)
    finally:
        for obj in (sock, raw_sock):
            if obj is not None:
                try:
                    obj.close()
                except Exception:
                    pass


def _main_isolate_id(http_base):
    """The app's main isolate, from getVM."""
    ok, vm = _vm_service_rpc(http_base, "getVM")
    if not ok:
        return None, vm
    isolates = (vm or {}).get("isolates") or []
    if not isolates:
        return None, "no running isolates"
    main = next((i for i in isolates if "main" in (i.get("name") or "").lower()), isolates[0])
    return main.get("id"), "ok"


def _pause_isolate(http_base, timeout=AUTO_HOLD_PAUSE_TIMEOUT):
    """Stop the app's main isolate and wait until it really is stopped.

    `pause` only enqueues the interrupt and answers before the isolate stops, so this polls
    `getIsolatePauseEvent`: a screencap taken on the way in could still catch the timer.
    """
    isolate_id, detail = _main_isolate_id(http_base)
    if not isolate_id:
        return False, detail
    ok, detail = _vm_service_rpc(http_base, "pause", {"isolateId": isolate_id})
    if not ok:
        ok, detail = _vm_service_rpc_ws(http_base, "pause", {"isolateId": isolate_id})
        if not ok:
            return False, detail
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        got, event = _vm_service_rpc(http_base, "getIsolatePauseEvent", {"isolateId": isolate_id})
        kind = ((event or {}).get("kind") or "") if got else ""
        if kind.startswith("Pause"):
            return True, kind
        time.sleep(0.1)
    return False, "the isolate never reported a pause"


def _resume_isolate(http_base):
    """Let the app run again after a paused capture."""
    isolate_id, _detail = _main_isolate_id(http_base)
    if not isolate_id:
        return False
    ok, _detail = _vm_service_rpc(http_base, "resume", {"isolateId": isolate_id})
    if ok:
        return True
    return _vm_service_rpc_ws(http_base, "resume", {"isolateId": isolate_id})[0]


def _paused_screencap(target, http_base, settle=0.2):
    """Screencap while the isolate is paused: the framebuffer keeps the last frame, so this is the screen.

    Returns (bytes|None, detail).
    """
    paused, detail = _pause_isolate(http_base)
    if not paused:
        return None, detail
    try:
        if settle:
            time.sleep(settle)
        data = _adb_screencap(target)
    finally:
        _resume_isolate(http_base)
    if not data:
        return None, "the screencap came back empty while the isolate was paused"
    return data, f"the isolate was paused ({detail}) and the frame came from the framebuffer"


def _auto_hold(root, target, base_bytes, src, cfg, session=None, vm_base=None):
    """Find the timed callback, hold it, prove it holds, and hand back a clean baseline.

    Candidates are tried nearest link first (same file, then same class, then a one-hop link), at most
    AUTO_HOLD_MAX_CANDIDATES of them: each one is guarded, reloaded, restarted, returned to, and checked again
    after the same delay that caught the navigation. A candidate that still navigates is reverted and the next
    one is tried. When no candidate can be guarded at all, the frame is taken with the isolate paused instead.

    Returns (status, payload, detail): "held" (payload = the fresh baseline), "paused" (payload = the frame
    captured while paused), or "stopped" (detail says why).
    """
    index = _TransientIndex(_dart_files(src) if os.path.isdir(src) else [src])
    findings = _transient_findings(index)
    if not findings:
        if index.guarded:
            return "stopped", None, (
                "the HILLCLIMB_HOLD guard is already in the source, so the running app is still on the old "
                "kernel: run `hc reload` then `hc reload --restart`, then capture again")
        return "stopped", None, (
            f"no timer/navigation pair found under {src}, so the auto-navigation cannot be identified and "
            "held: widen --src, or pass --allow-transient to keep this capture")
    candidates = _rank_transient_candidates(index, findings)
    for candidate in candidates:
        candidate["timer_s"] = _timer_seconds(index, candidate)
    print(f"auto-hold: {len(findings)} timed navigation(s) matched; trying the nearest {len(candidates)}")
    tried = []
    for number, finding in enumerate(candidates, 1):
        record = _apply_transient_guard(root, finding, fatal=False)
        if not record:
            tried.append(f"candidate {number} has no safe line to guard "
                         f"({finding['nav'][0]}:{finding['nav'][1]})")
            continue
        if session is not None:
            session.add(record)
        print(f"auto-hold: candidate {number}/{len(candidates)} - guard at {record['file']}:{record['line']} "
              f"({record['link']})")
        ok, detail = _auto_hold_cycle(root, target, cfg, vm_base, session=session, src=src)
        if not ok:
            tried.append(f"candidate {number} could not restart into the held screen ({detail})")
            _revert_record(root, record)
            continue
        baseline = _wait_until_settled(target, min_wait=0.35, max_wait=2.5)
        verdict, info = _runtime_transient_check(target, baseline)
        if verdict == "different-screen":
            tried.append(f"candidate {number} still navigated ({info['reason']})")
            print(f"auto-hold: candidate {number} did not hold ({info['reason']}); reverting it and trying the next")
            _revert_record(root, record)
            continue
        print(f"auto-hold: candidate {number} holds the screen ({info['reason']})")
        return "held", baseline, f"candidate {number}/{len(candidates)} held the screen: {record['link']}"

    reason = "; ".join(tried) or "no candidate could be guarded"
    short = [c for c in candidates if c.get("timer_s") is not None and c["timer_s"] < AUTO_HOLD_SHORT_TIMER_S]
    if short:
        seconds = min(c["timer_s"] for c in short)
        return "stopped", None, (
            f"{reason}. Pausing would lose the race here: the timer fires about {seconds:g}s after the screen is up, "
            "and the pause has to be issued, confirmed and screencapped inside that window. Two ways out that work: "
            "guard the callback by hand with `if (kDebugMode) return;`, or launch with "
            f"`{_launch_command(root)} --dart-define=HILLCLIMB_HOLD=true` so the HILLCLIMB_HOLD guard compiles in")
    print(f"auto-hold: no candidate held ({reason}); falling back to pausing the isolate for the frame")
    ok, detail = _auto_hold_cycle(root, target, cfg, vm_base, session=session, src=src)
    if not ok:
        return "stopped", None, (f"{reason}. The isolate-pause fallback needs the screen back first, and that "
                                 f"failed: {detail}")
    frame, pause_detail = _paused_screencap(target, vm_base)
    if not frame:
        return "stopped", None, f"{reason}. The isolate-pause fallback did not work either: {pause_detail}"
    return "paused", frame, f"captured the frame with the isolate paused ({pause_detail})"


def _transient_gate(root, target, base_bytes, src=None, allow_transient=False, shot_path=None,
                    auto_hold=True, session=None, cfg=None, vm_base=None):
    """Confirm the baseline after the fact: a screen that walks away on its own gets held, never captured wrong.

    Returns {"status": ..., "bytes": <a replacement baseline when there is one>, "detail": ...}: the caller
    writes `bytes` back over the capture and carries on from there.
    """
    if cfg is None:
        cfg = config_for(root)
    verdict, info = _runtime_transient_check(target, base_bytes)
    if verdict == "stable":
        return {"status": "stable"}
    if verdict == "same-screen-change":
        print(f"frame moved after {info['delay_s']}s but the screen stayed put ({info['reason']})")
        return {"status": "same-screen"}
    print(f"TRANSIENT_SCREEN: a different screen appeared {info['delay_s']}s after the baseline "
          f"({info['reason']})", file=sys.stderr)
    if allow_transient:
        print("capturing anyway (--allow-transient)", file=sys.stderr)
        return {"status": "allowed"}
    if not src:
        _drop_shot(shot_path)
        die("transient screen: the app navigated on its own, so this capture would be the destination screen, "
            "not the screen under review.\n"
            "  re-run with `--src lib` (or the screen's own folder) so the timed callback is located and held, "
            "or pass --allow-transient to keep this capture.")

    if not auto_hold:
        index = _TransientIndex(_dart_files(src))
        findings = _transient_findings(index)
        if not findings:
            _drop_shot(shot_path)
            if index.guarded:
                die("transient screen: the HILLCLIMB_HOLD guard is already in the source, so the running app is "
                    "still on the old kernel.\n  run `hc reload` then `hc reload --restart`, then capture again.")
            die(f"transient screen: no timer/navigation pair found under {src}, so the auto-navigation cannot be "
                "identified and held.\n  widen --src, or pass --allow-transient to keep this capture.")
        if len(findings) > 1:
            _drop_shot(shot_path)
            lines = "\n".join(
                f"  - timer {f['timer'][0]}:{f['timer'][1]} -> navigate {f['nav'][0]}:{f['nav'][1]} ({f['link']})"
                for f in findings)
            die("transient screen: several timed navigations match, so none was guarded:\n" + lines +
                "\n  narrow --src to the screen's own folder, or pass --allow-transient.")
        record = _apply_transient_guard(root, findings[0])
        _drop_shot(shot_path)
        die(f"transient screen held: guard inserted at {record['file']}:{record['line']}\n"
            f"  timer    {record['timer_kind']} at {record['timer'][0]}:{record['timer'][1]}\n"
            f"  navigate {record['nav'][0]}:{record['nav'][1]}\n"
            f"  link     {record['link']}\n"
            "  next: run `hc reload` then `hc reload --restart`, then capture again.\n"
            f"  cleanup: `hc hold {root} --revert` once the climb is done.")

    status, payload, detail = _auto_hold(root, target, base_bytes, src, cfg, session=session, vm_base=vm_base)
    if status in ("held", "paused"):
        print(f"auto-hold: {detail}")
        return {"status": status, "bytes": payload, "detail": detail}
    _drop_shot(shot_path)
    die("transient screen: the app navigated on its own and the automatic hold could not stop it.\n"
        f"  {detail}\n"
        "  fix: put `if (kDebugMode) return;` in front of the timed navigation by hand, pass --allow-transient "
        "to keep this capture, or pass --no-auto-hold to go back to the step-by-step stop.")


def cmd_hold(args):
    root = args.run_dir
    holds = load(_hold_path(root), [])
    holds = holds if isinstance(holds, list) else []
    pending = [h for h in holds if not h.get("reverted")]
    if getattr(args, "revert", False):
        if not pending:
            print("hold: nothing to revert")
            return
        for h in pending:
            kind = h.get("kind") or "guard"
            existed = bool(h.get("file")) and os.path.exists(h["file"])
            path, removed = _revert_hold_record(h)
            h["reverted"] = True
            h["reverted_at"] = now()
            if kind == "hook-file":
                print(f"removed {path}" if removed else f"hold: {path} was already gone")
                continue
            if not existed:
                print(f"hold: {path} is gone; dropping the record", file=sys.stderr)
                continue
            print(f"reverted {path}" + ("" if removed else " (the inserted line was not found)"))
        dump(_hold_path(root), holds)
        print("now run `hc reload` once so timed navigation works normally again.")
        return
    if not pending:
        print("hold: no pending transient holds")
        return
    for h in pending:
        kind = h.get("kind") or "guard"
        if kind != "guard":
            print(f"pending hook edit: {h['file']}  ({h['when']})")
            print(f"  line:     {(h.get('line_text') or '').strip()}")
            print(f"  why:      {h.get('note') or 'wired ext.hillclimb.navigate'}")
            continue
        print(f"pending hold: {h['file']}:{h['line']}  ({h['when']})")
        print(f"  guard:    {h['guard_line'].strip()}")
        print(f"  timer:    {h['timer'][0]}:{h['timer'][1]}")
        print(f"  navigate: {h['nav'][0]}:{h['nav'][1]}  ({h['link']})")
    print(f"revert with `hc hold {root} --revert` once the climb is done (mandatory cleanup).")


def cmd_preflight(args):
    target = args.target
    dart_files = []
    if os.path.isfile(target) and target.endswith(".dart"):
        dart_files = [target]
    elif os.path.isdir(target):
        for dp, _, files in os.walk(target):
            for f in sorted(files):
                if f.endswith(".dart") and not f.endswith((".g.dart", ".freezed.dart")):
                    dart_files.append(os.path.join(dp, f))
    else:
        die(f"preflight: path not found or not a .dart file/dir: {target}")

    issues = []
    has_theme_hook = False
    has_locale_hook = False
    dark_theme_app_files = []
    localized_app_files = []
    for path in dart_files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if "ext.hillclimb.setTheme" in text:
            has_theme_hook = True
        if "ext.hillclimb.setLocale" in text:
            has_locale_hook = True
        if "MaterialApp(" in text and "darkTheme:" in text:
            dark_theme_app_files.append(path)
        if "MaterialApp(" in text and ("supportedLocales:" in text or "localizationsDelegates:" in text):
            localized_app_files.append(path)
        lines = text.splitlines()
        if "Scaffold(" in text and "SafeArea(" not in text:
            issues.append((path, 1, "missing-safearea", "Scaffold found without SafeArea; verify status/gesture bar insets."))
        if "MaterialApp(" in text and "debugShowCheckedModeBanner: false" not in text:
            issues.append((path, 1, "debug-banner", "MaterialApp without `debugShowCheckedModeBanner: false`; banner leaks into shots."))
        for idx, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("//"):
                continue
            for code, rx, msg in PREFLIGHT_RULES:
                if rx.search(line):
                    issues.append((path, idx, code, msg))

    for finding in _transient_findings(_TransientIndex(dart_files)):
        nav_path, nav_line, _nav_kind = finding["nav"]
        issues.append((nav_path, nav_line, "transient-screen", _transient_issue_text(finding)))

    if dark_theme_app_files and not has_theme_hook:
        issues.append((
            dark_theme_app_files[0], 1, "missing-theme-hook",
            "MaterialApp defines `darkTheme:` without `ext.hillclimb.setTheme`; add a standalone "
            "kDebugMode extension file (never overwrite existing kDebugMode code) for instant in-app dark capture.",
        ))
    if localized_app_files and not has_locale_hook:
        issues.append((
            localized_app_files[0], 1, "missing-locale-hook",
            "MaterialApp defines `supportedLocales:` without `ext.hillclimb.setLocale`; add it to the "
            "standalone kDebugMode extension file to enable automatic `--locales en,ar` capture at 0 tokens.",
        ))

    if not issues:
        print(f"preflight OK: checked {len(dart_files)} file(s), 0 UI warnings.")
        return

    print(f"preflight: {len(issues)} warning(s) across {len(dart_files)} file(s):\n")
    for path, lineno, code, msg in issues:
        print(f"  [{code:<16}] {path}:{lineno}")
        for detail in msg.splitlines():
            print(f"                     {detail}")
    if args.strict:
        sys.exit(1)


# ---------- free design lint (0 tokens) ----------

LINT_WHITELIST = re.compile(r"theme|typography|text_theme", re.I)
LINT_RAW_FONT = re.compile(r"fontSize:\s*\d")
LINT_HEX = re.compile(r"Color\(0x")
LINT_NAMED = re.compile(r"Colors\.[a-z]")
LINT_SIZE = re.compile(r"\b(height|width):\s*(\d{1,2})(\.\d+)?\b")
LINT_SPACER_SIZEDBOX = re.compile(r"\b(?:const\s+)?SizedBox\s*\(\s*(?:height|width)\s*:\s*\d+(?:\.\d+)?\s*,?\s*\)")
LINT_TOUCH = re.compile(r"\b(Button|IconButton|InkWell|GestureDetector|ListTile)\b")
LINT_TEXT_SCALE = re.compile(r"textScalerOf|TextScaler|textScaleFactor")


def _dart_files(path):
    if os.path.isfile(path) and path.endswith(".dart"):
        return [path]
    found = []
    if os.path.isdir(path):
        for dp, _, files in os.walk(path):
            for f in sorted(files):
                if f.endswith(".dart") and not f.endswith((".g.dart", ".freezed.dart")):
                    found.append(os.path.join(dp, f))
    return found


def cmd_lint(args):
    root = args.run_dir
    path = getattr(args, "path", None) or "lib"
    files = _dart_files(path)
    findings = []
    text_scale_found = False
    for fp in files:
        text = open(fp, encoding="utf-8", errors="ignore").read()
        lines = text.splitlines()
        text_scale_found = text_scale_found or bool(LINT_TEXT_SCALE.search(text))
        whitelisted = bool(LINT_WHITELIST.search(fp))
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("//"):
                continue
            if not whitelisted and LINT_RAW_FONT.search(line):
                findings.append((fp, i, "raw-fontsize", "suspect",
                                 "Raw fontSize; use the Material 3 textTheme tokens."))
            if not whitelisted and (LINT_HEX.search(line) or LINT_NAMED.search(line)):
                findings.append((fp, i, "hardcoded-color", "suspect",
                                 "Hard-coded Color; use Theme.of(context).colorScheme."))
            # Ignore 1D layout spacers like `const SizedBox(height: 12)`
            if LINT_SPACER_SIZEDBOX.search(line):
                continue
            m = LINT_SIZE.search(line)
            if m and float(m.group(2)) < 48:
                near = LINT_TOUCH.search("".join(lines[max(0, i - 4):i + 3]))
                level = "suspect" if near else "info"
                findings.append((fp, i, "touch-target", level,
                                 f"{m.group(1)} {m.group(2)} < 48dp"
                                 + (" on an interactive control." if near else ".")))
    if files and not text_scale_found:
        findings.append((path, 0, "text-scale", "warning",
                         "no text-scale handling found; test at textScaler 1.3"))

    suspects = [f for f in findings if f[3] == "suspect"]
    info = [f for f in findings if f[3] == "info"]
    if findings:
        print(f"lint: {len(files)} dart file(s), {len(suspects)} suspect(s), {len(info)} info")
        for fp, lineno, check, level, msg in findings:
            where = f"{fp}:{lineno}" if lineno else fp
            print(f"  [{level:<7}] {check:<15} {where}")
            print(f"            {msg}")
    else:
        print(f"lint OK: checked {len(files)} dart file(s), no suspects.")

    dump(os.path.join(root, "lint.json"), {
        "path": path, "files": len(files), "suspects": len(suspects),
        "findings": [{"file": fp, "line": lineno, "check": check, "level": level, "message": msg}
                     for fp, lineno, check, level, msg in findings],
        "saved": now(),
    })
    if getattr(args, "strict", False) and suspects:
        die(f"lint --strict: {len(suspects)} suspect(s); fix them before capturing", 1)


# ---------- reporting views (logs + compare-html with Summary Mode, Timeline & Interactive Comparator) ----------

def round_rows(root):
    base = os.path.join(root, "rounds")
    if not os.path.isdir(base):
        return []
    rows = []

    def natural(name):
        if name == "final":
            return (2, 0, name)
        m = re.match(r"(\d+)(.*)$", name)
        return (0, int(m.group(1)), m.group(2)) if m else (1, 0, name)

    for d in sorted(os.listdir(base), key=natural):
        score = load(os.path.join(base, d, "verdict.json"))
        comp = load(os.path.join(base, d, "compare-verdict.json"))
        rows.append({"label": d, "score": score, "compare": comp})
    return rows


def state_of(row):
    if row["score"] and row["score"].get("complete") is False:
        return "pending"
    if row["compare"] and row["compare"].get("complete"):
        c = row["compare"]
        if c.get("skeptic_pending"):
            return "pending"
        if c.get("decision"):
            return c["decision"]
        pick = c.get("better_overall")
        new_letter = "A" if (c.get("mapping") or {}).get("A") == "new" else "B"
        blocking = [r for r in (c.get("regressions") or []) if r.get("worse_in") == new_letter]
        if pick == "new" and blocking:
            return "reverted"
        return {"new": "kept", "kept": "reverted", "same": "reverted"}.get(pick, pick or "?")
    if row["score"] and row["score"].get("complete"):
        return "scored"
    return "empty"


SEV_ORDER = {"high": 0, "medium": 1, "low": 2}


def cmd_logs(args):
    root = args.run_dir
    cfg = config_for(root)
    rows = round_rows(root)
    if args.round:
        rows = [r for r in rows if r["label"] == args.round]
        if not rows:
            die(f"no round {args.round} in {root}")
    if not rows:
        print("no rounds yet")
        return
    criteria = cfg.get("criteria") or next(
        (r["score"]["criteria"] for r in rows if r["score"] and r["score"].get("criteria")), [])

    head = ["round", "state"] + criteria + ["overall", "pick"]
    widths = [max(len(h), 6) for h in head]

    def line(cells):
        return "  ".join(str(c).ljust(w) for c, w in zip(cells, widths))

    print(line(head))
    print("-" * (sum(widths) + 2 * (len(widths) - 1)))
    previous = {}
    for r in rows:
        s = r["score"] if r["score"] and r["score"].get("complete") else {}
        scores = s.get("scores", {})
        cells = [r["label"], state_of(r)]
        is_repeat = bool(r["label"]) and r["label"][-1].isalpha() and r["label"][0].isdigit()
        for c in criteria:
            v = scores.get(c)
            delta = ""
            if not is_repeat and c in previous and isinstance(v, int):
                d = v - previous[c]
                if d:
                    delta = f" ({'+' if d > 0 else ''}{d})"
            cells.append(f"{v if v is not None else '-'}{delta}")
        cells.append(scores.get("overall", "-"))
        cells.append((r["compare"] or {}).get("better_overall", "-"))
        print(line(cells))
        if scores and not is_repeat:
            previous = {k: v for k, v in scores.items() if isinstance(v, int)}
    print(f"budget: {cfg.get('rounds')} rounds")
    warn = bias_warning(root)
    if warn:
        print(warn)
    verbose = not args.round
    print()
    for r in rows:
        if verbose:
            print(f"\n{_bold('round ' + str(r['label']))}  ({state_of(r)})")
        s = r["score"] or {}
        if s.get("verdict"):
            print(f'  "{s["verdict"]}"')
        comp = r["compare"] or {}
        if comp.get("why"):
            print(f'  blind pick {comp.get("better_overall")}: {comp.get("why")}')
        for f in sorted(s.get("findings", []), key=lambda f: SEV_ORDER.get(f.get("severity"), 3)):
            print(f"  [{f.get('severity','?'):<6}] {f.get('criterion','?')}: {f.get('defect','')}")
            print(f"           where: {f.get('evidence','')}")
            print(f"           fix:   {f.get('fix','')}")
        for reg in comp.get("regressions", []):
            print(f"  [regression in {reg.get('worse_in')}] {reg.get('evidence')}: {reg.get('what')}")
        sk = comp.get("skeptic")
        if sk:
            print(f"  skeptic ({sk.get('case')}): {len(sk.get('confirmed') or [])} confirmed, "
                  f"{len(sk.get('retracted') or [])} retracted")
    open_round = None
    for r in rows:
        if state_of(r) in ("kept", "scored") and r["score"] and r["score"].get("findings"):
            open_round = r
    if open_round and not args.round:
        findings = open_round["score"]["findings"]
        if findings:
            print(f"\n{_bold('still open after round ' + str(open_round['label']))}: {len(findings)} finding(s)")


CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { margin: 0; padding: 24px; font: 15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
       background: #0f1115; color: #e8eaee; max-width: 1400px; margin-inline: auto; }
h1 { font-size: 22px; margin: 0 0 6px; }
h2 { font-size: 14px; text-transform: uppercase; letter-spacing: .07em; color: #9aa3b2; margin: 30px 0 12px; border-bottom: 1px solid #252a34; padding-bottom: 6px; }
h3 { font-size: 15px; margin: 18px 0 8px; color: #d5dae3; }
.meta { color: #9aa3b2; font-size: 13px; margin-bottom: 12px; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; }
.grid.cols3 { grid-template-columns: repeat(3, 1fr); }
figure { margin: 0; background: #171a21; border: 1px solid #252a34; border-radius: 10px; overflow: hidden; }
figure img { display: block; width: 100%; height: auto; background: #000; }
figure img.lb-zoomable { cursor: zoom-in; }
figcaption { padding: 8px 10px; font-size: 12px; color: #9aa3b2; border-bottom: 1px solid #252a34; display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap; }
table { border-collapse: collapse; width: 100%; font-size: 14px; background: #171a21; border-radius: 10px; overflow: hidden; }
th, td { text-align: left; padding: 9px 12px; border-bottom: 1px solid #252a34; vertical-align: top; }
th { color: #9aa3b2; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .05em; background: #13161c; }
.pill { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; text-transform: uppercase; }
.high { background: #4c1d1d; color: #ffb4b4; } .medium { background: #4a3512; color: #ffd79a; }
.low { background: #1e3547; color: #a8d8ff; }
.kept { background: #12351f; color: #8ff0b0; } .reverted { background: #3b1a1f; color: #ffb0b8; }
.scored, .pending, .empty { background: #23272f; color: #c2c9d4; }
.card { background: #171a21; border: 1px solid #252a34; border-radius: 10px; padding: 12px 14px; margin-bottom: 10px; }
.card b { color: #fff; } .where { color: #8d96a5; font-size: 13px; margin-top: 4px; }
.badge-state { background: #222938; color: #8ab4f8; padding: 2px 7px; border-radius: 6px; font-size: 11px; font-weight: 600; }
.cmp-tabs { display: inline-flex; gap: 4px; }
.cmp-tab { background: #23272f; color: #c2c9d4; border: 1px solid #323846; border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; cursor: pointer; }
.cmp-tab.active { background: #2d5be3; border-color: #4c78f5; color: #fff; }
.cmp-pct { font-size: 11px; color: #9aa3b2; }
.cmp-pane { display: none; position: relative; }
.cmp-pane.active { display: block; }
.cmp-slider-wrap { position: relative; overflow: hidden; user-select: none; }
.cmp-slider-wrap .cmp-before { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; clip-path: inset(0 calc(100% - var(--pos, 50%)) 0 0); pointer-events: none; }
.cmp-divider { position: absolute; top: 0; bottom: 0; left: var(--pos, 50%); width: 2px; background: #fff; box-shadow: 0 0 8px rgba(0,0,0,.85); pointer-events: none; transform: translateX(-1px); }
.cmp-divider::after { content: "◀ ▶"; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); background: rgba(15,17,21,.9); color: #fff; border: 1px solid #fff; border-radius: 999px; font-size: 10px; padding: 3px 6px; white-space: nowrap; }
.cmp-range { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; z-index: 3; }
.cmp-tag { position: absolute; top: 8px; padding: 2px 7px; border-radius: 5px; font-size: 10px; font-weight: 700; background: rgba(15,17,21,.78); color: #fff; pointer-events: none; z-index: 2; }
.cmp-tag.left { left: 8px; } .cmp-tag.right { right: 8px; }
.cmp-hold-wrap { position: relative; cursor: pointer; user-select: none; }
.cmp-hold-wrap .cmp-hold-before { display: none; }
.cmp-hold-wrap.showing-before .cmp-hold-after { display: none; }
.cmp-hold-wrap.showing-before .cmp-hold-before { display: block; }
.cmp-hold-hint { position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%); background: rgba(15,17,21,.82); color: #e8eaee; padding: 3px 10px; border-radius: 999px; font-size: 11px; pointer-events: none; }
.diff-legend { display: flex; gap: 12px; padding: 6px 10px; font-size: 11px; color: #9aa3b2; background: #13161c; border-top: 1px solid #252a34; }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; vertical-align: middle; }
.dot-old { background: #ff4b4b; } .dot-new { background: #00d7be; }
#lightbox { display: none; position: fixed; inset: 0; background: rgba(0,0,0,.88); z-index: 9999; align-items: center; justify-content: center; padding: 24px; cursor: zoom-out; }
#lightbox.open { display: flex; }
#lightbox img { max-width: 95vw; max-height: 92vh; border-radius: 8px; box-shadow: 0 10px 40px rgba(0,0,0,.6); }
"""

LIGHTBOX_JS = """
<div id="lightbox" onclick="this.classList.remove('open')"><img id="lb-img" src="" alt="zoom"></div>
<script>
document.querySelectorAll('figure img.lb-zoomable').forEach(img => {
  img.addEventListener('click', () => {
    document.getElementById('lb-img').src = img.src;
    document.getElementById('lightbox').classList.add('open');
  });
});
document.querySelectorAll('.cmp-card').forEach(card => {
  const tabs = card.querySelectorAll('.cmp-tab');
  const panes = card.querySelectorAll('.cmp-pane');
  tabs.forEach(btn => {
    btn.addEventListener('click', () => {
      const mode = btn.dataset.mode;
      tabs.forEach(t => t.classList.toggle('active', t === btn));
      panes.forEach(p => p.classList.toggle('active', p.dataset.mode === mode));
    });
  });
  const range = card.querySelector('.cmp-range');
  const wrap = card.querySelector('.cmp-slider-wrap');
  if (range && wrap) {
    range.addEventListener('input', () => wrap.style.setProperty('--pos', range.value + '%'));
  }
  const hold = card.querySelector('.cmp-hold-wrap');
  if (hold) {
    const showBefore = () => hold.classList.add('showing-before');
    const showAfter = () => hold.classList.remove('showing-before');
    hold.addEventListener('pointerdown', showBefore);
    hold.addEventListener('pointerup', showAfter);
    hold.addEventListener('pointerleave', showAfter);
    hold.addEventListener('pointercancel', showAfter);
  }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') document.getElementById('lightbox').classList.remove('open');
});
</script>
"""


def _format_capture_title(rel):
    """Turn 'light/state-filter-sheet.png' into ('light', 'State: filter-sheet')."""
    norm = rel.replace("\\", "/")
    parts = norm.split("/")
    theme = parts[0] if len(parts) > 1 else "default"
    fname = os.path.splitext(parts[-1])[0]
    if fname == "screen":
        kind = "Base Screen"
    elif fname.startswith("state-"):
        kind = f"State: {fname[6:]}"
    elif fname.startswith("screen-scroll-"):
        kind = f"Scroll #{fname[14:]}"
    else:
        kind = fname
    return theme, kind


def _is_climb_complete(rows, budget):
    if "final" in rows:
        return True
    decided = [r for lbl, r in rows.items() if lbl.isdigit() and lbl != "0" and state_of(r) in ("kept", "reverted")]
    return len(decided) >= max(1, int(budget or 4))


def cmd_compare_html(args):
    root = args.run_dir
    all_rows = round_rows(root)
    rows = {r["label"]: r for r in all_rows}
    if not rows:
        die(f"no rounds in {root}")
    cfg = config_for(root)

    explicit_label = getattr(args, "label", None)
    force_summary = bool(getattr(args, "summary", False))
    auto_summary = (explicit_label is None) and _is_climb_complete(rows, cfg.get("rounds", 4))
    is_summary = force_summary or auto_summary

    if is_summary:
        kept = args.kept or ("0" if "0" in rows else all_rows[0]["label"])
        target_label = explicit_label if (explicit_label and explicit_label != "final") else (last_kept(root) or kept)
        html_path = os.path.join(root, "review-summary.html")
        title_text = f"{cfg.get('screen')} — Full Climb Summary (Baseline {kept} vs Final {target_label})"
    else:
        target_label = explicit_label or all_rows[-1]["label"]
        if target_label not in rows:
            die(f"no round {target_label} in {root}")
        kept = args.kept or last_kept(root, exclude=target_label)
        html_path = os.path.join(root, f"review-{target_label}.html")
        title_text = f"{cfg.get('screen')} — round {target_label}"

    prev = rows.get(kept) if kept else None
    target_row = rows.get(target_label) or {}

    new_imgs = dict(_collect_images(os.path.join(root, "shots", target_label)))
    old_imgs = dict(_collect_images(os.path.join(root, "shots", kept))) if kept else {}
    pairs = sorted(set(new_imgs) | set(old_imgs))
    has_cmp = bool(kept)
    has_pillow = _has_pillow()

    parts = [f"<!doctype html><meta charset='utf-8'><title>{_esc(title_text)}</title><style>{CSS}</style>"]
    parts.append(f"<h1>{_esc(title_text)}</h1>")
    state = "summary" if is_summary else state_of(target_row)
    pill_cls = "kept" if is_summary else state
    parts.append(f"<div class='meta'>mode <span class='pill {_esc(pill_cls)}'>{_esc(state)}</span>")
    if kept:
        parts.append(f" · baseline/kept: <b>round {_esc(kept)}</b> vs candidate: <b>round {_esc(target_label)}</b>")
    warning = bias_warning(root)
    if warning:
        parts.append(f" · <span style='color:#ffb4b4'>{_esc(warning)}</span>")
    parts.append("</div>")

    # Score comparison table: Baseline (0) vs Final (if available) or Target round score
    base_score_doc = (rows.get("0") or {}).get("score") if is_summary else (prev.get("score") if prev else None)
    final_score_doc = (rows.get("final") or {}).get("score") if (is_summary and "final" in rows) else target_row.get("score")
    if base_score_doc and base_score_doc.get("scores") and final_score_doc and final_score_doc.get("scores"):
        right_hdr = "final score" if (is_summary and "final" in rows) else f"round {target_label}"
        left_hdr = "round 0 (baseline)" if is_summary else f"round {kept}"
        parts.append(f"<h2>Scores</h2><table><tr><th>criterion</th><th>{_esc(left_hdr)}</th><th>{_esc(right_hdr)}</th><th>change</th></tr>")
        for key in (final_score_doc.get("criteria") or cfg.get("criteria") or []) + ["overall"]:
            a = (base_score_doc.get("scores") or {}).get(key)
            b = (final_score_doc.get("scores") or {}).get(key)
            if a is None or b is None:
                continue
            d = b - a
            cls = "kept" if d > 0 else ("reverted" if d < 0 else "")
            mark = f"<span class='pill {cls}'>{'+' if d > 0 else ''}{d}</span>" if d else "0"
            parts.append(f"<tr><td>{_esc(key)}</td><td>{_esc(a)}</td><td>{_esc(b)}</td><td>{mark}</td></tr>")
        parts.append("</table>")

    # Full Progression Timeline (always in summary mode, or when --all-rounds is passed)
    show_timeline = is_summary or bool(getattr(args, "all_rounds", False))
    if show_timeline and len(all_rows) > 1:
        parts.append("<h2>Progression Timeline</h2>")
        parts.append("<table><tr><th>round</th><th>outcome</th><th>blind pick</th><th>skeptic</th><th>summary / reason</th></tr>")
        for r in all_rows:
            r_lbl = r["label"]
            r_state = state_of(r)
            r_comp = r.get("compare") or {}
            r_score = r.get("score") or {}
            pick_txt = r_comp.get("better_overall") or "-"
            if r_comp.get("mapping") and pick_txt in ("new", "kept"):
                m = r_comp["mapping"]
                folder = "A" if m.get("A") == pick_txt else "B"
                pick_txt = f"{pick_txt} (folder {folder})"
            sk = r_comp.get("skeptic")
            sk_txt = f"{sk.get('case')}: {len(sk.get('confirmed') or [])} confirmed, {len(sk.get('retracted') or [])} retracted" if sk else "-"
            reason = r_comp.get("why") or r_score.get("verdict") or "-"
            parts.append(
                f"<tr><td><b>{_esc(r_lbl)}</b></td>"
                f"<td><span class='pill {_esc(r_state)}'>{_esc(r_state)}</span></td>"
                f"<td>{_esc(pick_txt)}</td>"
                f"<td>{_esc(sk_txt)}</td>"
                f"<td>{_esc(reason)}</td></tr>"
            )
        parts.append("</table>")

    def img_src(fpath):
        if args.embed:
            with open(fpath, "rb") as fh:
                return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")
        return os.path.relpath(fpath, os.path.dirname(html_path)).replace(os.sep, "/")

    grid_cls = "grid cols3" if has_cmp else "grid"
    parts.append("<h2>Captures (Base Screen &amp; Interactive States)</h2>")
    for rel in pairs:
        theme_name, kind_name = _format_capture_title(rel)
        parts.append(f"<h3><span class='badge-state'>{_esc(theme_name)}</span> &nbsp;{_esc(kind_name)} <span class='where'>({_esc(rel)})</span></h3>")
        parts.append(f"<div class='{grid_cls}'>")
        old_src = img_src(old_imgs[rel]) if rel in old_imgs else None
        new_src = img_src(new_imgs[rel]) if rel in new_imgs else None

        for lbl, src_val in ((f"round {kept}" if kept else "kept", old_src), (f"round {target_label}", new_src)):
            if src_val:
                parts.append(f"<figure><figcaption><span>{_esc(lbl)}</span><span>{_esc(kind_name)}</span></figcaption>"
                             f"<img class='lb-zoomable' src='{_esc(src_val)}' alt='{_esc(lbl)} {_esc(rel)}'></figure>")
            else:
                parts.append(f"<figure><figcaption><span>{_esc(lbl)}</span><span>{_esc(kind_name)}</span></figcaption>"
                             f"<div style='padding:40px;text-align:center;color:#8d96a5'>not captured</div></figure>")

        if has_cmp:
            if old_src and new_src:
                diff_src = None
                pct_badge = ""
                if has_pillow:
                    diff_tag = f"{kept}-vs-{target_label}" if is_summary else target_label
                    diff_out = os.path.join(root, ".diff_cache", diff_tag, rel.replace(os.sep, "_").replace("/", "_"))
                    ok, pct = _make_diff_heatmap(old_imgs[rel], new_imgs[rel], diff_out)
                    if ok:
                        diff_src = img_src(diff_out)
                        pct_badge = f"<span class='cmp-pct'>{pct}% changed</span>"

                diff_tab = "<button type='button' class='cmp-tab' data-mode='diff'>Diff</button>" if diff_src else ""
                parts.append("<figure class='cmp-card'><figcaption>"
                             "<span class='cmp-tabs'>"
                             "<button type='button' class='cmp-tab active' data-mode='slider'>Slider</button>"
                             "<button type='button' class='cmp-tab' data-mode='hold'>Hold</button>"
                             f"{diff_tab}</span>{pct_badge}</figcaption>")
                parts.append("<div class='cmp-pane active' data-mode='slider'>"
                             "<div class='cmp-slider-wrap' style='--pos:50%'>"
                             f"<img src='{_esc(new_src)}' alt='after {_esc(rel)}'>"
                             f"<img class='cmp-before' src='{_esc(old_src)}' alt='before {_esc(rel)}'>"
                             "<div class='cmp-divider'></div>"
                             f"<span class='cmp-tag left'>Before (r{_esc(kept)})</span>"
                             f"<span class='cmp-tag right'>After (r{_esc(target_label)})</span>"
                             "<input type='range' class='cmp-range' min='0' max='100' value='50' aria-label='Before/After slider'>"
                             "</div></div>")
                parts.append("<div class='cmp-pane' data-mode='hold'>"
                             "<div class='cmp-hold-wrap'>"
                             f"<img class='cmp-hold-after' src='{_esc(new_src)}' alt='after {_esc(rel)}'>"
                             f"<img class='cmp-hold-before' src='{_esc(old_src)}' alt='before {_esc(rel)}'>"
                             "<span class='cmp-hold-hint'>Press &amp; hold to view Before</span>"
                             "</div></div>")
                if diff_src:
                    parts.append("<div class='cmp-pane' data-mode='diff'>"
                                 f"<img class='lb-zoomable' src='{_esc(diff_src)}' alt='diff {_esc(rel)}'>"
                                 "<div class='diff-legend'>"
                                 "<span><span class='dot dot-old'></span>Old / moved from</span>"
                                 "<span><span class='dot dot-new'></span>New / moved to</span>"
                                 "</div></div>")
                parts.append("</figure>")
            else:
                parts.append("<figure><figcaption>compare</figcaption>"
                             "<div style='padding:40px;text-align:center;color:#8d96a5'>no pair</div></figure>")
        parts.append("</div>")

    score = final_score_doc or {}
    comp = target_row.get("compare") or {}
    if score.get("verdict") or comp.get("why"):
        parts.append("<h2>Reviewer Notes</h2>")
        if score.get("verdict"):
            parts.append(f"<div class='card'><b>Score verdict:</b> {_esc(score['verdict'])}</div>")
        if comp.get("why"):
            parts.append(f"<div class='card'><b>Blind pick ({_esc(comp.get('better_overall'))}):</b> {_esc(comp['why'])}</div>")

    findings = sorted(score.get("findings", []), key=lambda f: SEV_ORDER.get(f.get("severity"), 3))
    if findings:
        parts.append("<h2>Open Findings</h2>")
        for f in findings:
            sev = f.get("severity", "low")
            parts.append("<div class='card'>"
                         f"<span class='pill {_esc(sev)}'>{_esc(sev)}</span> <b>{_esc(f.get('criterion','?'))}</b><br>"
                         f"{_esc(f.get('defect',''))}"
                         f"<div class='where'>{_esc(f.get('evidence',''))}</div>"
                         f"<div class='where'>fix: {_esc(f.get('fix',''))}</div></div>")
    regs = comp.get("regressions", [])
    if regs:
        parts.append("<h2>Regressions</h2>")
        for r in regs:
            parts.append(f"<div class='card'><span class='pill high'>regression</span> "
                         f"worse in {_esc(r.get('worse_in'))}<div class='where'>{_esc(r.get('evidence'))}: {_esc(r.get('what'))}</div></div>")
    if score.get("strengths"):
        parts.append("<h2>Strengths to Keep</h2><div class='card'>" + "<br>".join(_esc(s) for s in score["strengths"]) + "</div>")

    parts.append(LIGHTBOX_JS)
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))
    print(f"wrote {html_path}")
    if args.open:
        import webbrowser
        webbrowser.open("file://" + os.path.abspath(html_path))
    elif not args.embed:
        print("open it in a browser (or re-run with --embed for a single shareable file)")


def cmd_status(args):
    root = args.run_dir
    cfg = config_for(root)
    states_cnt = len(cfg.get("states") or [])
    print(f"{cfg.get('screen')}  |  {', '.join(cfg.get('criteria', []))}  |  budget {cfg.get('rounds')}  |  states {states_cnt}")
    rounds = sorted(os.listdir(os.path.join(root, "rounds"))) if os.path.isdir(os.path.join(root, "rounds")) else []
    for label in rounds:
        parts = []
        v = load(os.path.join(rd(root, label), "verdict.json"))
        if v and v.get("complete") and "scores" in v:
            parts.append(f"overall {v['scores']['overall']}")
        elif v:
            parts.append(f"score pending ({v.get('reason')})")
        c = load(os.path.join(rd(root, label), "compare-verdict.json"))
        if c and c.get("complete"):
            parts.append(f"picked {c.get('better_overall')}")
        elif c:
            parts.append(f"compare pending ({c.get('reason')})")
        print(f"  {label:<6} {' | '.join(parts) or 'no verdict yet'}")
    holds = load(_hold_path(root), [])
    pending = [h for h in holds if not h.get("reverted")] if isinstance(holds, list) else []
    if pending:
        print(f"  cleanup: {len(pending)} transient hold(s) still in the source - `hc hold {root} --revert`")


def cmd_locate(args):
    root, label = args.run_dir, args.label
    base = os.path.join(root, "upload", label)
    if not os.path.isdir(base):
        base = os.path.join(root, "shots", label)
    if not os.path.isdir(base):
        die(f"no shots for {label}")
    for _, full in _collect_images(base):
        print(os.path.abspath(full))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    p = argparse.ArgumentParser(prog="hillclimb")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("plan"); s.add_argument("run_dir"); s.add_argument("--screen"); s.add_argument("--criteria")
    s.add_argument("--rounds", type=int, default=4); s.add_argument("--themes")
    s.add_argument("--locales", help="optional comma-separated locales to switch via ext.hillclimb.setLocale (e.g. en,ar)")
    s.add_argument("--storage-state", help="a saved app-state snapshot to load before capturing "
                                           "(see `hc storage save`)")
    s.add_argument("--motion", choices=list(MOTION_MODES),
                   help="record the screen next to the still captures: off (default), video, filmstrip, gif, apng")
    s.add_argument("--reviewer-mode", choices=["manual", "api", "subagent"],
                   help="reviewer dispatch mode: manual (default), api (vision API; provider inferred from "
                        "GEMINI_API_KEY / OPENAI_API_KEY / OPENROUTER_API_KEY, or pass --api), or isolated subagent")
    s.add_argument("--subagent-model", help="model for isolated subagent reviewer (e.g. pro, flash, inherit)")
    s.add_argument("--return-mode", choices=["manual", "hook", "nav-steps", "auto"],
                   help="how to return to the target screen/tab after reload/restart (0 tokens)")
    s.add_argument("--reload-method", choices=["flutter-run", "dds", "manual"],
                   help="how to recompile & hot reload between rounds: flutter-run (background daemon), dds (VS Code Run & Debug URI), or manual")
    s.add_argument("--vm-service-uri", help="Dart VM Service / DDS URI from IDE Debug Console (used with --reload-method dds)")
    s.add_argument("--route", help="optional Flutter route name for ext.hillclimb.navigate (e.g. /checkout)")
    s.add_argument("--base-tab", help="optional base tab index or label for ext.hillclimb.resetView / nav fallback")
    s.set_defaults(fn=cmd_plan)

    s = sub.add_parser("discover"); s.add_argument("run_dir")
    s.add_argument("--all", action="store_true", help="include status/navigation bar nodes")
    s.add_argument("--limit", type=int, default=25, help="max elements to print to stdout (0 = all; full list always saved)")
    s.add_argument("--xml-file", help="parse an existing uiautomator XML file instead of calling adb")
    gd = s.add_mutually_exclusive_group(); gd.add_argument("--emu", action="store_true"); gd.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_discover)

    s = sub.add_parser("state"); s.add_argument("run_dir")
    s.add_argument("action", choices=["list", "add", "remove", "clear"])
    s.add_argument("name", nargs="?")
    s.add_argument("--pick", type=int, help="1-based index from `hc discover`")
    s.add_argument("--tap", help="label or text of the interactive widget")
    s.add_argument("--tap-id", help="Semantics identifier / resource-id")
    s.add_argument("--tap-rel", help="relative screen coordinates X,Y (0.0..1.0) for icon-only buttons")
    s.add_argument("--reset", default="back", help="how to return to base screen: back | back:N | tap_again | tap:<label> | none")
    s.add_argument("--scroll-before", type=int, default=0, help="scroll down N swipes before tapping (for below-the-fold triggers)")
    s.add_argument("--pre-tap", action="append", metavar="TARGET",
                   help="tap a prerequisite widget before the main trigger (repeatable for nested sheets/dialogs/menus/drawers)")
    s.add_argument("--fill", action="append", metavar="TARGET=TEXT",
                   help="fill text into an input before tapping trigger (repeatable; TARGET is #N, label, or X,Y)")
    s.add_argument("--hide-keyboard", action="store_true",
                   help="dismiss soft keyboard (BACK) after --fill steps and before tapping trigger")
    s.add_argument("--wait-ms", type=int, default=550, help="animation settle delay in ms (default: 550)")
    s.set_defaults(fn=cmd_state)

    s = sub.add_parser("shots"); s.add_argument("run_dir"); s.add_argument("label")
    s.add_argument("--themes", help="comma-separated themes: light, dark, or light,dark")
    s.add_argument("--locales", help="optional comma-separated locales via ext.hillclimb.setLocale (e.g. en,ar)")
    s.add_argument("--scroll", nargs="?", const="auto", default="auto",
                   help="scroll mode: auto (default, detects scrollable screens up to 5 pages), 0/off, or N pages")
    s.add_argument("--resume", action="store_true")
    s.add_argument("--stitch", action="store_true")
    s.add_argument("--keep-duplicate-dark", action="store_true",
                   help="keep dark capture even when identical to light (app ignores system uimode)")
    s.add_argument("--src", help="Dart source path (lib, or the screen's own folder) so a screen that "
                                 "navigates on its own can be located and held before the capture")
    s.add_argument("--probe", action="store_true",
                   help="settle the frame loop before capturing "
                        "(needs the probe extensions: hc probe --install --src lib)")
    s.add_argument("--no-hold-check", action="store_true",
                   help="skip the second frame taken after the baseline (turns the transient check off)")
    s.add_argument("--allow-transient", action="store_true",
                   help="capture even when the screen navigates away on its own")
    s.add_argument("--no-auto-hold", action="store_true",
                   help="stop at the first self-navigation and print the steps instead of holding it, "
                        "reloading, returning and re-capturing on its own (auto-hold is on by default)")
    g = s.add_mutually_exclusive_group(); g.add_argument("--both", action="store_true")
    g.add_argument("--emu", action="store_true"); g.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_shots)

    s = sub.add_parser("probe"); s.add_argument("run_dir"); s.add_argument("--label", default="0")
    s.add_argument("--quiet-ms", type=int, default=PROBE_QUIET_MS)
    s.add_argument("--timeout-ms", type=int, default=PROBE_TIMEOUT_MS)
    s.add_argument("--install", action="store_true", help="write the debug-only probe file and wire it next to runApp(")
    s.add_argument("--src", help="Dart source folder, for --install")
    s.set_defaults(fn=cmd_probe)

    s = sub.add_parser("storage", help="save or apply the app's SharedPreferences snapshot")
    s.add_argument("run_dir"); s.add_argument("action", choices=["save", "apply"])
    s.add_argument("--to", help="where to write the snapshot (save; default <run_dir>/storage_state.json)")
    s.add_argument("--from", dest="from_path", help="the snapshot to load (apply; default <run_dir>/storage_state.json)")
    s.add_argument("--package", help="the app package, when the app on screen is not the one to read")
    s.add_argument("--restart", action="store_true", help="force-stop and relaunch the app after applying")
    s.add_argument("--emu", action="store_true"); s.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_storage)

    s = sub.add_parser("size"); s.add_argument("image"); s.add_argument("max_side", nargs="?", type=int, default=1100)
    s.set_defaults(fn=cmd_size)

    s = sub.add_parser("brief"); s.add_argument("run_dir"); s.add_argument("label")
    s.add_argument("--compare"); s.add_argument("--no-clip", action="store_true")
    s.add_argument("--strict-delta", action="store_true", help="upload changed captures only without base screen theme context")
    s.add_argument("--all-states", action="store_true", help="upload all states even if unchanged from kept round")
    s.set_defaults(fn=cmd_brief)

    s = sub.add_parser("save"); s.add_argument("run_dir"); s.add_argument("label"); s.add_argument("reply", nargs="?")
    s.add_argument("--compare"); s.add_argument("--clip", action="store_true")
    s.set_defaults(fn=cmd_save)

    s = sub.add_parser("diff"); s.add_argument("run_dir"); s.add_argument("kept"); s.add_argument("new")
    s.add_argument("--fast", action="store_true")
    s.set_defaults(fn=cmd_diff)

    s = sub.add_parser("start"); s.add_argument("run_dir"); s.add_argument("--screen"); s.add_argument("--criteria")
    s.add_argument("--rounds", type=int, default=4); s.add_argument("--label"); s.add_argument("--themes")
    s.add_argument("--locales", help="optional comma-separated locales via ext.hillclimb.setLocale (e.g. en,ar)")
    s.add_argument("--no-compare", action="store_true"); s.add_argument("--golden", action="store_true")
    s.add_argument("--golden-from", metavar="DIR",
                   help="stage golden/widget-test images from DIR into shots/<label>/<theme>/ (theme from a "
                        "light|dark folder or file name) and judge them; implies --golden")
    s.add_argument("--scroll", nargs="?", const="auto", default="auto",
                   help="scroll mode: auto (default, detects scrollable screens up to 5 pages), 0/off, or N pages")
    s.add_argument("--resume", action="store_true"); s.add_argument("--stitch", action="store_true")
    s.add_argument("--fast", action="store_true", help="blind A/B compare only (skip scoring pass)")
    s.add_argument("--kept", help="kept round to compare against")
    s.add_argument("--strict-delta", action="store_true", help="upload changed captures only without base screen theme context")
    s.add_argument("--all-states", action="store_true", help="upload all states even if unchanged (disables delta token filter)")
    s.add_argument("--no-clip", action="store_true", help="do not copy prompt to clipboard")
    s.add_argument("--keep-duplicate-dark", action="store_true",
                   help="keep dark capture even when identical to light (app ignores system uimode)")
    s.add_argument("--src", help="Dart source path (lib, or the screen's own folder) so a screen that "
                                 "navigates on its own can be located and held before the capture")
    s.add_argument("--probe", action="store_true",
                   help="settle the frame loop before capturing "
                        "(needs the probe extensions: hc probe --install --src lib)")
    s.add_argument("--no-hold-check", action="store_true",
                   help="skip the second frame taken after the baseline (turns the transient check off)")
    s.add_argument("--allow-transient", action="store_true",
                   help="capture even when the screen navigates away on its own")
    s.add_argument("--no-auto-hold", action="store_true",
                   help="stop at the first self-navigation and print the steps instead of holding it, "
                        "reloading, returning and re-capturing on its own (auto-hold is on by default)")
    s.add_argument("--lint-path", help="path the free design lint scans (default: lib)")
    s.add_argument("--strict", action="store_true", help="abort before capture while lint finds a suspect")
    s.add_argument("--api", choices=["gemini", "openai", "openrouter"], help="optional automated vision API call")
    s.add_argument("--api-model"); s.add_argument("--api-url")
    s.add_argument("--storage-state", help="a saved app-state snapshot to load before capturing "
                                           "(see `hc storage save`)")
    s.add_argument("--motion", choices=list(MOTION_MODES),
                   help="record the screen next to the still captures: off (default), video, filmstrip, gif, apng")
    s.add_argument("--reviewer-mode", choices=["manual", "api", "subagent"],
                   help="override configured reviewer mode for this run (api infers the provider from "
                        "GEMINI_API_KEY / OPENAI_API_KEY / OPENROUTER_API_KEY unless --api names one)")
    s.add_argument("--subagent-model", help="override isolated subagent reviewer model (e.g. pro, flash)")
    s.add_argument("--return-mode", choices=["manual", "hook", "nav-steps", "auto"],
                   help="override configured return-to-screen mode")
    s.add_argument("--reload-method", choices=["flutter-run", "dds", "manual"],
                   help="override how to recompile & hot reload between rounds")
    s.add_argument("--vm-service-uri", help="Dart VM Service / DDS URI from IDE Debug Console (used with --reload-method dds)")
    s.add_argument("--route", help="optional Flutter route name for ext.hillclimb.navigate")
    s.add_argument("--base-tab", help="optional base tab index or label for resetView")
    g = s.add_mutually_exclusive_group(); g.add_argument("--both", action="store_true")
    g.add_argument("--emu", action="store_true"); g.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_start)

    s = sub.add_parser("finish"); s.add_argument("run_dir"); s.add_argument("label"); s.add_argument("reply", nargs="?")
    s.add_argument("--clip", action="store_true", help="read reviewer reply directly from clipboard")
    s.add_argument("--compare", nargs="?", const="__CLIP__", metavar="REPLY",
                   help="blind-comparison reply file (or omit filename when using --clip)")
    s.add_argument("--skeptic", metavar="REPLY", help="skeptic follow-up reply for a contested round")
    s.add_argument("--kept")
    s.add_argument("--fast", action="store_true", help="decide on blind A/B only (no score check)")
    s.add_argument("--no-clip", action="store_true")
    s.add_argument("--api", choices=["gemini", "openai", "openrouter"])
    s.add_argument("--api-model"); s.add_argument("--api-url")
    s.set_defaults(fn=cmd_finish)

    s = sub.add_parser("nav"); s.add_argument("run_dir")
    s.add_argument("action", choices=["list", "add", "remove", "clear", "run"])
    s.add_argument("index", nargs="?", help="1-based index for remove")
    s.add_argument("--tap", help="Semantics/text label to tap (supports multi-locale '|' aliases)")
    s.add_argument("--tap-rel", help="relative coordinates X,Y (0.0..1.0)")
    s.add_argument("--back", action="store_true", help="press Android BACK")
    s.add_argument("--scroll-up", action="store_true", help="swipe back toward top")
    s.add_argument("--scroll-down", action="store_true", help="swipe downward")
    s.add_argument("--wait-ms", type=int, default=600, help="settle delay in ms (default: 600)")
    s.add_argument("--return-mode", choices=["manual", "hook", "nav-steps", "auto"], help="override return mode for run")
    s.add_argument("--after-restart", action="store_true", help="use ext.hillclimb.navigate instead of resetView")
    gn = s.add_mutually_exclusive_group(); gn.add_argument("--emu", action="store_true"); gn.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_nav)

    s = sub.add_parser("reload"); s.add_argument("run_dir")
    s.add_argument("--restart", action="store_true", help="request Hot Restart instead of Hot Reload")
    s.add_argument("--no-return", action="store_true", help="skip automatic return-to-screen after reload")
    s.add_argument("--return-mode", choices=["manual", "hook", "nav-steps", "auto"], help="override return mode")
    s.add_argument("--reload-method", choices=["flutter-run", "dds", "manual"], help="override reload method")
    s.add_argument("--vm-service-uri", help="override/save VM Service / DDS URI from IDE Debug Console")
    gr = s.add_mutually_exclusive_group(); gr.add_argument("--emu", action="store_true"); gr.add_argument("--device", action="store_true")
    s.set_defaults(fn=cmd_reload)

    s = sub.add_parser("settle"); s.add_argument("run_dir"); s.add_argument("decision", nargs="?")
    s.add_argument("--list", action="store_true"); s.add_argument("--clear", action="store_true")
    s.set_defaults(fn=cmd_settle)

    s = sub.add_parser("preflight"); s.add_argument("target", help="Dart file or directory to inspect")
    s.add_argument("--strict", action="store_true", help="exit 1 if any warning is found")
    s.set_defaults(fn=cmd_preflight)

    s = sub.add_parser("hold"); s.add_argument("run_dir")
    s.add_argument("--revert", action="store_true",
                   help="remove the transient-screen guards this run inserted (mandatory cleanup)")
    s.set_defaults(fn=cmd_hold)

    s = sub.add_parser("lint"); s.add_argument("run_dir")
    s.add_argument("--path", help="dart file or directory to scan (default: lib)")
    s.add_argument("--strict", action="store_true", help="exit 1 if any suspect is found")
    s.set_defaults(fn=cmd_lint)

    s = sub.add_parser("next"); s.add_argument("run_dir"); s.set_defaults(fn=cmd_next)
    s = sub.add_parser("logs"); s.add_argument("run_dir"); s.add_argument("--round"); s.set_defaults(fn=cmd_logs)
    s = sub.add_parser("compare-html"); s.add_argument("run_dir"); s.add_argument("label", nargs="?")
    s.add_argument("--kept"); s.add_argument("--summary", action="store_true", help="compare baseline 0 vs last kept + full timeline")
    s.add_argument("--all-rounds", action="store_true", help="include full progression timeline table")
    s.add_argument("--embed", action="store_true"); s.add_argument("--open", action="store_true")
    s.set_defaults(fn=cmd_compare_html)
    s = sub.add_parser("status"); s.add_argument("run_dir"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("locate"); s.add_argument("run_dir"); s.add_argument("label"); s.set_defaults(fn=cmd_locate)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
