"""Where the skill's own files are."""
import os


HERE = os.path.dirname(os.path.abspath(__file__))


SKILL = os.path.dirname(os.path.dirname(HERE))


TEMPLATE = os.path.join(SKILL, "assets", "preview-template.html")


CSS = os.path.join(SKILL, "assets", "preview.css")


JS = os.path.join(SKILL, "assets", "preview.js")


EXIT_BAD_SPEC = 2
