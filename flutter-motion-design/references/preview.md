# The motion preview

A plan line is not a decision. `list.stagger · 450 ms · outCubic` tells the user nothing they can
judge, and "35 ms apart" is not a thing anyone can picture. So every proposal is drawn before it is
built: one self-contained HTML page, one card per proposal, each card holding a 412 × 915 frame with
the real proposed screen moving in it, and the numbers under the frame.

The page is the decision. Build it, hand it over, and let the user pick.

## When to generate it

* **After `scripts/pick.py` returns a plan, before any Dart.** One page for the whole plan: the rows
  it chose, in the mode it resolved.
* **When one row changes** on a screen that is already built (a different mode, a different row for
  the same event). One card is a fine page.
* **When an exclusion is the open question.** Draw the row that was excluded and the row that was
  chosen side by side; the exclusion is easier to accept when it can be seen.

Not for a plan with one obvious row and nothing to compare, and not for a fix with no choice in it
(a missing reduced-motion gate, a controller that is never disposed).

## The loop

1. **Read the project's tokens** (Step 1 of `SKILL.md`). The preview is drawn in them or not at all:
   the script refuses a spec without colours, type roles and radii.
2. **Write the spec** as JSON. Each proposal names a catalogue row and the geometry.
3. **`./mp check spec.json`** - validates, resolves every row against the catalogue, and prints the
   numbers the page will show.
4. **`./mp build spec.json -o motion-preview.html`** - one file, no dependencies, no network.
5. **Hand over the page, not the path**: attach the HTML in the chat, or send a URL to it. It is one
   file with no CDN and no request of any kind, so it opens offline on a phone.
6. **The user picks.** Build with the numbers printed on the card they picked.
7. **Keep the spec** next to the screen (`docs/motion/<screen>.json`) so the page can be rebuilt.

```sh
./mp check docs/motion/tasks.json
./mp build docs/motion/tasks.json -o docs/motion/tasks.html
./mp build docs/motion/tasks.json -o preview.html --open
```

Python 3.9+, standard library only. Exit code 2 means the spec is wrong and stderr names the field.

## What a proposal may say, and what it may not

The timing is **not** yours to write. A proposal names a row:

```json
{
  "id": "rows-in",
  "name": "The tasks land in reading order",
  "group": "Lists",
  "order": 1,
  "row": "list.stagger",
  "mode": "medium",
  "why": "One screenful, 35 ms apart: the list assembles instead of appearing.",
  "targets": ["row1", "row2", "row3"],
  "motion": {
    "from": {"opacity": 0, "y": 16},
    "to": {"opacity": 1, "y": 0},
    "stagger": 35,
    "staggerMax": 5
  }
}
```

`group` is the area the proposal belongs to (Navigation, Lists, Overlays, Media) and `order` is where
it sits inside that group; the page draws one section per group, in that order. `mode` is the pace
this card opens in and the one its numbers are printed for.

The script reads `references/catalogue.md` with the selector's own parser and takes the duration for
the proposal's mode, the curve, and what reduced motion does from the row. It also reads the row's
cost tier and prints it. If the row is not used in that mode, if it animates nothing, if its curve is
`physics` or `platform`, or if the id does not exist, `check` stops and says which and why. There is
no path from a spec to a duration the catalogue does not contain.

What the spec does supply is the geometry: which blocks move, from where to where, and the stagger
order. Draw the row's `target` sentence - "fade plus rise from below" is a y offset and an opacity,
"scales 0.92 to 1" is a scale - and keep the travel honest to it.

A card's numbers therefore read: `Row list.stagger · medium · cost A`, then `450 ms`, then
`outCubic · Curves.easeOutCubic · Cubic(0.215, 0.61, 0.355, 1)`, the travel, the stagger, and the
total. A stagger makes the total longer than the row's duration, and the card prints both rather
than hiding the difference.

Springs are drawn with the same `SpringDescription` the row describes: `spring(400, 0.2)` becomes
`SpringDescription.withDurationAndBounce(duration: Duration(milliseconds: 400), bounce: 0.2)` in the
Dart, and the page solves the equivalent mass, stiffness and damping so the bounce can be watched,
printing what it solved and how far it overshoots.

## Choosing

The page is not a slideshow to watch; it is a form to fill in and hand back.

* **A checkbox on every card**, and the chosen card says so on itself: accent border, accent wash.
* **A checkbox on every group header**, with a live `2 / 4 chosen` count beside it. The group box goes
  indeterminate when only some of its cards are chosen.
* **A pace on every card**: `Calm | Medium | Bold` next to its checkbox. Switching it re-resolves the
  card from its own catalogue row and from the mode's row in `references/policy.md`, then rewrites the
  numbers, the Dart and the motion under it: a `nav.push` card set to Bold reads 1200 ms, rises 32 px
  and scales from 0.80, where Medium reads 600 ms, 16 px and 0.92. The toolbar's `Calm | Medium |
  Bold` is the apply-to-every-card control, not the card's own setting. A mode the card's row is not
  used in cannot be switched to: its button is disabled, and if the toolbar asks for that mode the
  card keeps its own and says on itself why.
* **Speed is a multiplier, not a mode**: `1x | 0.5x | 0.25x` slow down whatever the card's mode
  already resolved to. They never change a duration, so the numbers under the frame stay the numbers
  the mode resolves to.
* **A summary panel** that lists what was chosen, grouped by area, with the mode of each line and the
  page's default mode and theme. `Copy` puts that list on the clipboard as plain text; when the
  clipboard is blocked it selects the text instead and says to copy it with Ctrl/Cmd+C.
* **Selections survive** mode switches, speed changes, replay and the reduced-motion toggle. Nothing
  in the page rebuilds a card, so nothing can lose a tick.

The list comes back looking like this, which is all the next turn needs:

```
Chosen motions - Tasks list (default medium, light)

Navigation
  nav.push | medium | 600 ms | outCubic · Curves.easeOutCubic · Cubic(0.215, 0.61, 0.355, 1) - The screen arrives from the right
```

## What a mode changes

A mode is a pace, not a clock. It decides how far the motion travels, how big the scale change is,
how far apart the items are and how long the way out takes, not only how long the motion runs. Those
numbers live in `references/policy.md` and nowhere else, and the page reads that table for every
card it switches, so the page and the code the skill writes cannot disagree about what Bold means.

The spec is authored in the card's own mode, and that is the geometry it starts from. Another mode
scales it by the ratio between the two modes in policy's table: the travel, the distance from 1 in
`scale`, the stagger and the exit. Policy's own value is the cap, so a spec that asks for a stronger
scale than the mode allows lands on the mode's number rather than past it. A number the spec chose
for its own geometry keeps its shape: a sheet's 240 px rise becomes half of that in calm and twice it
in bold, and a splash staged 220 ms apart keeps its staging and moves with the pace.

Two things come from the catalogue row instead: the duration and the curve, and a row the catalogue
does not use in a mode cannot be switched to that mode at all. Reduced motion is per row, not per
mode: what it does is the row's `reduced` column whatever pace the card is in.

Opacity is not in the table. A row's fade is the row's own geometry, so it stays 0 to 1 across the
three modes while the clock, the travel, the scale and the stagger change around it.

## Reduced motion on the page

The page **never reads `prefers-reduced-motion`**. It is a preview of motion: a reviewer whose OS has
animation turned off still has to see what he is choosing, so every card opens with full motion. The
`Reduced motion` control is manual, per card and in the toolbar, and it is labelled preview only.

The guidance in `references/accessibility.md` is unchanged: the code the skill writes gates every
animation on `MediaQuery.disableAnimations` / `prefers-reduced-motion`, and the note under the card
says which of `instant`, `fade` or `none` that row resolves to.

## What the page cannot draw

Say this rather than let it be assumed:

* **Haptics and sound.** A row whose target mentions a haptic or a sound gets a side note on the
  card saying so. There is nothing to watch: it fires on the device. `like.save` and
  `state.success` are the usual ones.
* **`physics` and `platform` curves.** Gesture velocity and platform transitions are not a curve the
  page can run. `check` refuses those rows instead of inventing a substitute.
* **Cost tier C.** A row that needs a device profile gets a note on the card; a smooth DOM page
  proves nothing about a Flutter frame.
* **The project's font**, unless it is installed: the page may not fetch one, so it names the family
  and falls back to the system stack. Sizes, weights and spacing are exact; letterforms may differ.
* **Blur, shaders, Rive, Lottie.** The page animates position, scale and opacity on DOM elements.

## The frame

Each card's frame is drawn from `screen.blocks`, in order. An `id` makes a block a motion target;
`"screen"` addresses the whole content column.

| kind | fields | draws |
|---|---|---|
| `bar` | `title`, `trailing` | app bar with a hairline under it |
| `heading` | `text` | display-size heading |
| `text` | `text` | body paragraph, muted |
| `metric` | `label`, `value` | small caption over a display-size number |
| `card` | `title`, `meta`, `rows: [{label, value}]` | bordered card with key/value rows |
| `row` | `title`, `meta`, `value`, `leading` | list row with a hairline under it |
| `chips` | `items`, `active` | pill row, one active in the accent |
| `field` | `label`, `value` | labelled input box |
| `button` | `label`, `variant` (`primary` or `ghost`) | the action |
| `image` | `ratio`, `video` | media surface; `video` adds a play glyph |
| `logo` | `size` | the app's mark, drawn from the accent and the surface |
| `divider`, `space` | `size`, `grow` | hairline; gap, `grow: true` takes the slack |

Use the real content of the screen. The point of the frame is that the user recognises their screen.

## Rules that keep the page honest

* **Never invent a token.** Colours, type and radii come from the project, or the page is not built.
* **Two or three cards per decision.** Six is a survey, not a choice.
* **Name each card by what it does**, and keep the catalogue id visible on it.
* **No card without its reduced-motion toggle**, and the note under it says what the row's `reduced`
  column actually does: `instant`, `fade` or `none`.
* **Every proposal names its group**, or the page is one undifferentiated grid and the user has to
  hold the structure in his head.
* **The card's own mode wins.** The numbers, the Dart and the motion on a card all follow that card's
  mode; never print one mode's numbers under another mode's motion.
* **A mode that changes only the clock is the bug.** If switching Calm, Medium or Bold leaves the
  travel, the scale and the stagger where they were, the page is lying about the pace. Every mode
  reaches the geometry as well as the duration, and the speed buttons sit on top of it.
* **Do not hand-edit the page.** The script writes it, which is what keeps the numbers on the page
  and the numbers in the code identical.
