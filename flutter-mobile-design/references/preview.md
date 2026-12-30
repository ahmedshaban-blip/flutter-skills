# The motion preview

Read this when a plan involves motion, before any motion Dart is written.

A motion proposal written in words ("450 ms, easeOutCubic, 16 px rise, 35 ms stagger") cannot be judged. This skill draws it instead: one self-contained HTML page, one card per proposal, each card holding a 412 × 915 frame with the proposed shapes really in it and really moving, and under the frame the exact numbers that go into the Dart code. The page is the decision. Do not describe motion and ask the user to imagine it: build the page, hand it over, and let them pick.

## When to generate it

* **Every time you are about to propose motion** for a screen, sheet, dialog, list, splash, transition or micro-interaction, and before any Dart that implements it. Two or three proposals, one page.
* **When one motion changes** on a screen that is already built (a different curve, a shorter duration, no stagger). One proposal is a fine page: `check` and `build` cost a second.
* **When a motion audit found a problem** and the fix has a choice in it (spring or curve, stagger or not, sheet or dialog feel).

Not for a fix with no choice in it, such as a missing reduced-motion gate or a controller that is never disposed. There is nothing to compare.

## The loop

1. **Read the tokens first** (gate 3 in [gates.md](gates.md)). Colours, type and radii come from the project's theme, not from taste. The script refuses to run without them: a preview drawn in invented colours is a mockup, not a preview.
2. **Write the spec** as JSON, from the design plan you are about to build. Schema below; `assets/example-spec.json` is a full worked spec with three proposals.
3. **`mp check spec.json`** - it validates and prints what the page will show, proposal by proposal. Fix anything it reports before going further; the message names the field.
4. **`mp build spec.json -o motion-preview.html`** - one file, no dependencies, no network.
5. **Hand it over as a page, not a path.** Attach the HTML file in the chat (it opens offline), or serve it and send the URL: `python3 -m http.server 8000`, then `http://<your-ip>:8000/motion-preview.html`. On a phone the file opens straight from the attachment.
6. **The user picks.** Then implement exactly the numbers on the card they picked, and quote them in the Dart so the next reader can check them against the page.
7. **Keep the spec** next to the screen (for example `docs/motion/<screen>.json`) so the preview can be rebuilt when the motion changes later.

## Command line

```sh
mp check  spec.json                                  # validate, print the numbers
mp build  spec.json -o motion-preview.html           # write the page
mp build  spec.json -o preview.html --open           # and open it in the default browser
```

`mp` is the short wrapper next to this skill; `python3 scripts/motion_preview.py ...` is the same thing. Python 3.9+, standard library only, no browser needed to build. Exit code 2 means the spec is wrong and stderr names the field.

## The spec

```json
{
  "title": "Order detail - three motion options",
  "screen": {
    "name": "Order detail", "mode": "medium",
    "tokens": {
      "colors": {"surface": "#FBF8F3", "surfaceAlt": "#F2EDE4", "text": "#1C1A17",
                 "muted": "#6E675E", "accent": "#1F5E4A", "onAccent": "#FFFFFF", "border": "#E2DACD"},
      "type": {"family": "<the project's font>",
               "display": {"size": 34, "weight": 600, "height": 1.05, "tracking": -0.8},
               "title": {"size": 19, "weight": 600, "height": 1.25, "tracking": -0.2},
               "body": {"size": 15, "weight": 400, "height": 1.5, "tracking": 0},
               "label": {"size": 11, "weight": 600, "height": 1.2, "tracking": 0.9}},
      "radii": {"card": 22, "button": 16}, "unit": 4
    },
    "frame": {"width": 412, "height": 915},
    "blocks": [
      {"kind": "bar", "id": "bar", "title": "Order 2481", "trailing": "Today"},
      {"kind": "metric", "id": "total", "label": "Total due", "value": "EGP 1,248"},
      {"kind": "row", "id": "row1", "title": "Yirgacheffe", "meta": "Ethiopia, washed", "value": "500 g"},
      {"kind": "space", "grow": true},
      {"kind": "button", "id": "cta", "label": "Place order"}
    ]
  },
  "proposals": [
    {"id": "rows-arrive", "name": "The two bags land in reading order",
     "interaction": "List item enter", "mode": "medium",
     "why": "35 ms apart, so the eye reads down the list instead of the whole block appearing at once.",
     "targets": ["row1", "row2"],
     "motion": {"duration": 450, "curve": "easeOutCubic",
                "from": {"opacity": 0, "y": 16}, "to": {"opacity": 1, "y": 0},
                "stagger": 35, "staggerMax": 5, "holdMs": 900},
     "reduced": {"duration": 120}}
  ]
}
```

Every field the script needs is above. Defaults: `frame` 412 × 915, `mode` `medium`, `unit` 4, `stagger` 0, `staggerMax` the number of targets, `holdMs` 900.

### Blocks

The frame is drawn from these, in order, top to bottom. An `id` makes a block addressable as a motion target. The whole content column is addressable as `screen`.

| kind | fields | draws |
|---|---|---|
| `bar` | `title`, `trailing` | app bar with a hairline under it |
| `heading` | `text` | display-size heading |
| `text` | `text` | body paragraph, muted |
| `metric` | `label`, `value` | small caption over a display-size number |
| `card` | `title`, `meta`, `rows: [{label, value}]` | bordered card with key/value rows |
| `row` | `title`, `meta`, `value`, `leading` (`dot` or none) | list row with a hairline under it |
| `chips` | `items: [..]`, `active` | pill row, one active in the accent |
| `field` | `label`, `value` | labelled input box |
| `button` | `label`, `variant` (`primary` or `ghost`) | the action |
| `divider` | - | hairline |
| `space` | `size`, `grow` | gap; `grow: true` takes the slack and pushes what follows down |

Use the real content of the screen: the actual header, the actual total, the actual row titles. The point of the frame is that the user recognises their screen, not a wireframe of it.

### Motion

| field | meaning |
|---|---|
| `duration` | milliseconds, the number that goes into `Duration(milliseconds:)`. Omit it for a spring: it is filled with the settle time |
| `curve` | a Flutter curve name (`easeOutCubic`, `easeOutQuint`, `easeOutBack`, ...), or `{"kind": "cubic", "points": [x1, y1, x2, y2]}`, or `{"kind": "spring", "mass": 1, "stiffness": 240, "damping": 26}` |
| `from` / `to` | any of `opacity`, `y`, `x`, `scale`. Logical pixels, the same units the Dart uses |
| `stagger` | milliseconds between targets, in `targets` order |
| `staggerMax` | how many targets stagger before the rest join the last one |
| `holdMs` | how long the settled state is held before the loop starts again |
| `exit` | optional `{duration, curve, from, to}` for the way out. With an exit the card loops enter, hold, exit, hold |
| `reduced` | optional `{duration}`: what a user with animation off gets. `0` (the default) means the final state and nothing else; `120` means one short fade |

`targets` names the blocks that move. Order matters: it is the stagger order.

### Curves are the same curve

A CSS `cubic-bezier(x1, y1, x2, y2)` and Flutter's `Cubic(x1, y1, x2, y2)` are the same function, so the page solves the four control points exactly as Flutter does (bisect the x polynomial, evaluate y). A spring is not approximated: the page solves the damped oscillator from the same `SpringDescription(mass, stiffness, damping)` and settles on the same tolerance Flutter uses (0.001), which is why the card can say "settles in 705 ms, 0.79% overshoot" and mean it. The suite checks the two solvers against each other, and against the analytic peak of a spring, so the page and the Dart cannot drift apart.

## Rules that keep the page honest

* **Never invent a token.** Every colour, size, weight and radius comes from the project. If one is missing, ask (gate 3 in [gates.md](gates.md)) before drawing anything.
* **The project's font, never an outside one.** `family` is the font the project's theme configures, read before the spec is written. No other font is ever named in a spec or drawn on a page. If the project configures no font, use Cairo and say that it is the fallback, not a choice.
* **Two or three proposals, one decision.** More cards than that and the page stops being a choice.
* **Name each card by what it does**, not by its curve: "The rows land in reading order" beats "easeOutCubic 450 ms".
* **Say what each card costs**: the `why` line is one sentence on what the motion communicates.
* **No card without reduced motion.** The toggle is on every card, and the note under it says what someone who turned animation off actually sees.
* **No numbers that will not ship.** If you would not type that duration into the Dart, it does not belong on the card.

## What the page cannot show

Say this rather than let the user assume otherwise:

* **The project's font only if it is installed.** The page may not fetch a font, so `family` names the project's font and the page falls back to the system stack when it is not on the machine. With no font configured, Cairo is the documented fallback. Sizes, weights and spacing are exact; the letterforms may differ.
* **No blur, shader, Rive, Lottie or haptic.** The page animates position, scale and opacity on DOM elements. A proposal built on a fragment shader or a haptic cannot be shown here; describe that one and say why.
* **Not a Flutter frame.** 60 fps on a phone with a real widget tree is a different question from 60 fps on a DOM page. The numbers are the same; the frame cost is not, and [performance.md](performance.md) still decides whether the motion ships.
