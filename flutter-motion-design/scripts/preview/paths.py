"""Where the skill's own files are."""
import os


HERE = os.path.dirname(os.path.abspath(__file__))


SKILL = os.path.dirname(os.path.dirname(HERE))


TEMPLATE = os.path.join(SKILL, "assets", "preview-template.html")


EXIT_BAD_SPEC = 2
