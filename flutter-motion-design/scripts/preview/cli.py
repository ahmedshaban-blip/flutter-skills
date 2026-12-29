"""check and build."""
import argparse
import os
import sys
from .errors import SpecError
from .render_page import render
from .spec import normalize
from .spec_blocks import load_spec
from .modes import mode_payloads
from .numbers import motion_numbers
from .paths import EXIT_BAD_SPEC
from .render_page import render
from .spec_blocks import load_spec


def build(spec_path, out_path, open_after=False, quiet=False):
    spec = normalize(load_spec(spec_path))
    page = render(spec)
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    if not quiet:
        print("%s  (%d proposals, %d bytes, no external requests)"
              % (out_path, len(spec["proposals"]), len(page)))
        print("open it: %s" % os.path.abspath(out_path))
    if open_after:
        import webbrowser
        webbrowser.open("file://" + os.path.abspath(out_path))
    return spec, page


def _plain(text):
    return text.replace("<b>", "").replace("</b>", "")


def check(spec_path):
    spec = normalize(load_spec(spec_path))
    screen = spec["screen"]
    print("%s  %d x %d  mode %s  %d blocks  %d proposals"
          % (spec["title"], screen["frame"]["width"], screen["frame"]["height"],
             screen["mode"], len(screen["blocks"]), len(spec["proposals"])))
    warnings = 0
    for i, prop in enumerate(spec["proposals"], 1):
        rows = dict(motion_numbers(prop))
        flat = " | ".join("%s: %s" % (k, v.replace("<b>", "").replace("</b>", ""))
                          for k, v in rows.items())
        print("\n%d. %s  (%s, %s)" % (i, prop["name"], prop["id"], prop["mode"]))
        print("   moves: %s" % ", ".join(prop["targets"]))
        print("   %s" % flat)
        for mode in ("calm", "medium", "bold"):
            payload = mode_payloads(prop).get(mode) or {}
            if payload.get("unavailable"):
                print("   %-6s not used - %s" % (mode, payload["unavailable"]))
                continue
            rows = dict(payload["numbers"])
            print("   %-6s %d ms · %s · %s" % (
                mode, payload["duration"], _plain(rows.get("Travel", "no travel")),
                _plain(rows.get("Stagger", "no stagger"))))
        for warn in (prop["motion"] or {}).get("warnings", []):
            warnings += 1
            print("   ! %s" % warn)
    print("\n%s" % ("all proposals are consistent" if not warnings
                    else "%d warning(s) above" % warnings))
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="motion_preview",
        description="Render proposed motion as one self-contained HTML page.")
    sub = parser.add_subparsers(dest="cmd")

    p_build = sub.add_parser("build", help="write the preview page")
    p_build.add_argument("spec", help="the JSON description of the proposals")
    p_build.add_argument("-o", "--out", default="motion-preview.html",
                         help="where to write the page (default: motion-preview.html)")
    p_build.add_argument("--open", action="store_true", help="open it in a browser")
    p_build.add_argument("--quiet", action="store_true")

    p_check = sub.add_parser("check", help="validate the spec and print what it will show")
    p_check.add_argument("spec", help="the JSON description of the proposals")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 0
    try:
        if args.cmd == "build":
            build(args.spec, args.out, open_after=args.open, quiet=args.quiet)
        else:
            check(args.spec)
    except SpecError as exc:
        sys.stderr.write("spec error:\n")
        for problem in exc.problems:
            sys.stderr.write("  %s\n" % problem)
        return EXIT_BAD_SPEC
    return 0


if __name__ == "__main__":
    sys.exit(main())
