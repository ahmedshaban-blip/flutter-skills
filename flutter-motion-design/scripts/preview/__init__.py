"""The motion preview: a spec in, one self-contained HTML page out.

The pieces are small on purpose, and none of them is over 150 lines:

  paths         where the skill's files are
  errors        SpecError
  state         the catalogue loaded for this run
  curves        Flutter's Cubic and SpringSimulation, solved
  catalogue     reading references/catalogue.md, one row into numbers
  notes         what the page cannot draw, said on the card
  fields        validation primitives, every problem naming its field
  tokens        the project's colours, type, radii and frame
  spec_blocks   the frame's blocks, and the JSON file
  spec_motion   one proposal's motion
  spec          validate a whole spec
  numbers       the rows printed under a frame
  render_blocks the frame itself
  render_page   the page around the frames
  cli           check and build
"""
from .cli import build, check, main
from .catalogue import (CATALOGUE_CURVES, MODES, load_catalogue, row_motion,
                        spring_from_duration_bounce)
from .curves import (NAMED_CURVES, SPRING_TOLERANCE, cubic_value, spring_profile,
                     spring_value)
from .errors import SpecError
from .notes import row_side_note
from .numbers import dart_snippet, motion_numbers
from .paths import EXIT_BAD_SPEC
from .render_page import render
from .spec import normalize
from .spec_blocks import load_spec

__all__ = [
    "CATALOGUE_CURVES", "EXIT_BAD_SPEC", "MODES", "NAMED_CURVES", "SPRING_TOLERANCE",
    "SpecError", "build", "check", "cubic_value", "dart_snippet", "load_catalogue",
    "load_spec", "main", "motion_numbers", "normalize", "render", "row_motion",
    "row_side_note", "spring_from_duration_bounce", "spring_profile", "spring_value",
]
