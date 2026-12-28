#!/usr/bin/env python3
"""motion_preview.py - draw a motion plan before it is built.

  check   <spec.json>                     validate, resolve every row, print the numbers
  build   <spec.json> [-o OUT] [--open]   write one self-contained HTML page

A proposal names a catalogue row; the duration, curve and reduced-motion outcome
come from references/catalogue.md, read through the selector's own parser. The
engine lives in preview/ - see preview/__init__.py for the map.

Exit codes: 0 ok, 2 the spec is wrong (the message names the field).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from preview import *  # noqa: E402,F401,F403
from preview import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
