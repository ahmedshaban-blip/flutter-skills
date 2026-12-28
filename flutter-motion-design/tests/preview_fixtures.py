"""Fixtures shared by the preview tests: one worked spec, and one minimal spec."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import motion_preview as mp  # noqa: E402

EXAMPLE_SPEC = os.path.join(ROOT, "assets", "example-spec.json")
EXAMPLE_PAGE = os.path.join(ROOT, "assets", "example-preview.html")
TEMPLATE = os.path.join(ROOT, "assets", "preview-template.html")


def example_raw():
    with open(EXAMPLE_SPEC, "r", encoding="utf-8") as fh:
        return json.load(fh)


def minimal():
    """The smallest spec that should render: one screen, one proposal."""
    return {
        "screen": {
            "name": "Detail",
            "tokens": {
                "colors": {
                    "surface": "#FFFFFF", "surfaceAlt": "#F4F4F4", "text": "#111111",
                    "muted": "#666666", "accent": "#0F5132", "onAccent": "#FFFFFF",
                    "border": "#DDDDDD",
                },
                "type": {
                    "family": "Inter",
                    "display": {"size": 30, "weight": 600},
                    "title": {"size": 18, "weight": 600},
                    "body": {"size": 15},
                    "label": {"size": 11, "weight": 600},
                },
                "radii": {"card": 20, "button": 14},
            },
            "blocks": [
                {"kind": "bar", "id": "bar", "title": "Detail"},
                {"kind": "row", "id": "row1", "title": "One", "value": "1"},
                {"kind": "button", "id": "cta", "label": "Continue"},
            ],
        },
        "proposals": [{
            "id": "rows",
            "name": "Rows arrive",
            "targets": ["row1"],
            "motion": {
                "duration": 450,
                "curve": "easeOutCubic",
                "from": {"opacity": 0, "y": 16},
                "to": {"opacity": 1, "y": 0},
            },
        }],
    }


def errors_from(spec):
    try:
        mp.normalize(spec)
    except mp.SpecError as exc:
        return exc.problems
    return []


def build_page(spec, template=None):
    return mp.render(mp.normalize(spec), template=template)


def attributes(page):
    return re.findall(r'\\b(?:href|src|srcset|action|data-src)\\s*=\\s*"([^"]*)"', page)
